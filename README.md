# escolher-skills

Skill para o [Claude Code](https://claude.com/claude-code) que varre as skills **já instaladas**, escolhe as que melhor servem à tarefa atual e as carrega na sessão. Pergunta antes de usar as que gastam muitos tokens.

Útil para quem tem dezenas ou centenas de skills e nunca sabe qual usar.

## Como funciona

1. O Claude identifica o que você quer produzir.
2. `scripts/varrer.py` lê as descrições das skills no disco e devolve uma lista curta, ordenada pela combinação com os termos da tarefa, com custo estimado em tokens e estrelas do repositório no GitHub.
3. O Claude escolhe de 1 a 3 (até 5 em projetos de várias etapas).
4. As leves são carregadas direto. As pesadas (mais de 5 mil tokens ou que podem abrir agentes) só com a sua aprovação.

Nada é instalado, desativado ou apagado.

## Instalação

```bash
git clone https://github.com/albertoheinzm/escolher-skills ~/.claude/skills/escolher-skills
```

Requer Python 3.9 ou mais recente, sem outras dependências.

## Uso

Digite `/escolher-skills` ou peça "escolhe as melhores skills pra isso".

O script também roda sozinho:

```bash
python3 ~/.claude/skills/escolher-skills/scripts/varrer.py "landing page" frontend website
```

## Limites

- As estrelas são do repositório inteiro, não de cada skill, e servem só para desempate. `?` indica origem desconhecida.
- O custo é aproximado (caracteres ÷ 4) e conta só as instruções da skill, não o gasto de agentes que ela abrir.
- A consulta de estrelas usa a API pública do GitHub e envia apenas o nome dos repositórios. Fica guardada por 30 dias em `~/.cache/escolher-skills/`. Use `--sem-estrelas` para não consultar.
- Testada só no Linux.
