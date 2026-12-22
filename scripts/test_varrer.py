"""Rodar: python3 test_varrer.py"""
from varrer import AGENTES, frontmatter, normal, repo_github

fm = frontmatter('---\nname: x\ndescription: |\n  Linha um\n  linha dois\ndisable-model-invocation: true\n---\ncorpo')
assert fm["description"].split() == ["Linha", "um", "linha", "dois"]
assert fm["disable-model-invocation"] == "true"
assert frontmatter("sem cabeçalho") == {}
assert normal("Sequência Didática") == "sequencia didatica"
assert repo_github("git@github.com:dono/repo.git") == repo_github("https://github.com/dono/repo") == "dono/repo"
assert repo_github("https://gitlab.com/dono/repo") is None
assert AGENTES.search("multi-model workflow") and not AGENTES.search("escreva o plano")
print("ok")
