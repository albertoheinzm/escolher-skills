#!/usr/bin/env python3
"""Lista curta das skills instaladas que combinam com os termos dados. Só lê; não instala nem apaga.

uso: varrer.py [--top 15] [--projeto DIR] [--sem-estrelas] termo "termo composto" ...
"""
import argparse, json, math, os, re, subprocess, time, unicodedata, urllib.request
from pathlib import Path

CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
CACHE = Path.home() / ".cache/escolher-skills/estrelas.json"
DIAS_CACHE = 30
AGENTES = re.compile(r"sub-?agents?|subagentes?|spawn|parallel agents|multi-?(?:agent|model)|Task tool|Workflow tool", re.I)


def ler_json(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def normal(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def frontmatter(texto):
    m = re.match(r"---\s*\n(.*?)\n---", texto, re.S)
    campos, chave = {}, None
    for linha in (m.group(1) if m else "").splitlines():
        k = re.match(r"([\w-]+):\s*(.*)", linha)
        if k:
            chave = k.group(1)
            campos[chave] = "" if re.fullmatch(r"[|>][+-]?", k.group(2)) else k.group(2).strip("\"'")
        elif chave:
            campos[chave] += " " + linha.strip()
    return campos


def repo_github(url):
    m = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", url or "")
    return m.group(1) if m else None


def repo_git(pasta):
    try:
        r = subprocess.run(["git", "-C", str(pasta), "remote", "get-url", "origin"],
                           capture_output=True, text=True, timeout=5)
        return repo_github(r.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return None


def lista(v):
    return [v] if isinstance(v, str) else v if isinstance(v, list) else []


def arquivos_plugin(raiz, entrada):
    manifesto = ler_json(raiz / ".claude-plugin/plugin.json")
    pastas = {raiz / "skills"}
    pastas |= {raiz / s for s in lista(manifesto.get("skills")) + lista(entrada.get("skills"))}
    achados = {}
    for p in pastas:
        for f in [p / "SKILL.md", *p.glob("*/SKILL.md")]:
            if f.is_file():
                achados[f.resolve()] = f.parent.name
    for f in (raiz / "commands").glob("**/*.md"):
        achados[f.resolve()] = f.stem
    return achados


def coletar(projeto):
    """Gera (nome de chamada, arquivo, repositório ou None)."""
    for base in (projeto / ".claude/skills", CLAUDE / "skills"):
        for f in base.glob("*/SKILL.md"):
            real = f.resolve()
            # Sem link simbólico, o git do próprio projeto não diz de onde a skill veio.
            yield f.parent.name, real, repo_git(real.parent) if real != f.absolute() else None
    for f in (CLAUDE / "skills/synced").glob("*/*/SKILL.md"):
        yield "anthropic-skills:" + f.parent.name, f, None

    ativos = {}
    for s in (CLAUDE / "settings.json", projeto / ".claude/settings.json", projeto / ".claude/settings.local.json"):
        ativos.update(ler_json(s).get("enabledPlugins", {}))
    lojas = ler_json(CLAUDE / "plugins/known_marketplaces.json")
    entradas, repos = {}, {}
    for loja, d in lojas.items():
        local = Path(d["installLocation"])
        o = d.get("source", {})
        repos[loja] = o.get("repo") or repo_github(o.get("url")) or repo_git(local)
        for p in ler_json(local / ".claude-plugin/marketplace.json").get("plugins", []):
            entradas[f"{p['name']}@{loja}"] = p
    for chave, instalacoes in ler_json(CLAUDE / "plugins/installed_plugins.json").get("plugins", {}).items():
        if not ativos.get(chave):
            continue
        nome, _, loja = chave.rpartition("@")
        entrada = entradas.get(chave, {})
        o = entrada.get("source")
        repo = (o.get("repo") or repo_github(o.get("url"))) if isinstance(o, dict) else repos.get(loja)
        for inst in instalacoes:
            if inst.get("scope") != "user" and inst.get("projectPath") != str(projeto):
                continue
            for f, skill in arquivos_plugin(Path(inst["installPath"]), entrada).items():
                yield f"{nome}:{skill}", f, repo
    for m in (CLAUDE / "plugins/synced").glob("*/*/.claude-plugin/plugin.json"):
        raiz = m.parent.parent
        for f, skill in arquivos_plugin(raiz, {}).items():
            yield f"{ler_json(m).get('name', raiz.name)}:{skill}", f, None


def buscar_estrelas(repos):
    cache, agora = ler_json(CACHE), time.time()
    for r in repos:
        if agora - cache.get(r, {}).get("em", 0) < DIAS_CACHE * 86400:
            continue
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{r}", headers={"User-Agent": "skill-scan"})
            with urllib.request.urlopen(req, timeout=6) as resp:
                cache[r] = {"n": json.load(resp)["stargazers_count"], "em": agora}
        except (OSError, ValueError, KeyError):
            continue  # sem rede ou limite da API: usa o cache antigo ou mostra "?"
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache))
    return {r: cache[r]["n"] for r in repos if r in cache}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("termos", nargs="+")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--projeto", type=Path, default=Path.cwd())
    ap.add_argument("--sem-estrelas", action="store_true")
    a = ap.parse_args()

    skills = {}
    for nome, arq, repo in coletar(a.projeto.resolve()):
        if nome in skills or nome == "escolher-skills":
            continue
        try:
            texto = arq.read_text(errors="replace")
        except OSError:
            continue
        fm = frontmatter(texto)
        skills[nome] = {"nome": nome, "arq": arq, "repo": repo, "desc": fm.get("description", ""),
                        "tokens": len(texto) // 4, "agentes": bool(AGENTES.search(texto)),
                        "manual": fm.get("disable-model-invocation", "").lower() == "true",
                        "alvo_nome": normal(re.sub(r"[-_]", " ", nome.split(":")[-1])),
                        "alvo": normal(re.sub(r"[-_:]", " ", nome.split(":")[0]) + " " + fm.get("description", ""))}

    # Termo raro no acervo pesa mais; no nome da skill vale o triplo da descrição (o nome do plugin conta como descrição).
    padroes = [re.compile(r"\b" + re.escape(normal(t.replace("-", " ")))) for t in a.termos]
    for s in skills.values():
        s["pontos"] = 0
    for p in padroes:
        nos_nomes = [s for s in skills.values() if p.search(s["alvo_nome"])]
        nas_desc = [s for s in skills.values() if p.search(s["alvo"])]
        df = len({s["nome"] for s in nos_nomes + nas_desc})
        peso = math.log((len(skills) + 1) / (df + 1))
        for s in nos_nomes:
            s["pontos"] += 3 * peso
        for s in nas_desc:
            s["pontos"] += peso
    achadas = sorted((s for s in skills.values() if s["pontos"] > 0), key=lambda s: -s["pontos"])[:a.top]
    estrelas = {} if a.sem_estrelas else buscar_estrelas({s["repo"] for s in achadas if s["repo"]})

    print(f"{len(skills)} skills ativas varridas; {len(achadas)} candidatas (ordem: combinação com os termos)\n")
    for i, s in enumerate(achadas, 1):
        custo = "PESADA" if s["agentes"] or s["tokens"] > 5000 else "leve"
        n = estrelas.get(s["repo"])
        print(f"{i}. {s['nome']} | {custo} ~{s['tokens']} tokens{' + pode abrir agentes' if s['agentes'] else ''}"
              f" | estrelas: {n if n is not None else '?'}{' (' + s['repo'] + ')' if s['repo'] else ''}"
              f"{' | SÓ MANUAL' if s['manual'] else ''}")
        print(f"   {s['desc'][:260]}\n   {s['arq']}")


if __name__ == "__main__":
    main()
