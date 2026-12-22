---
name: escolher-skills
description: Varre todas as skills já instaladas no Claude Code, escolhe as que melhor servem ao projeto ou à tarefa atual e já as carrega na sessão, perguntando antes de usar as que gastam muitos tokens. Use SEMPRE que o usuário pedir "escolhe as skills", "quais skills usar", "usa as melhores skills", "varre minhas skills", "que skill serve pra isso", ou ao começar um projeto novo ou uma tarefa grande em que não esteja claro qual das muitas skills instaladas se aplica. Não serve para instalar skills novas da internet (use find-skills) nem para criar ou editar uma skill (use skill-creator).
---

# Escolher skills

Com muitas skills instaladas, a lista da sessão pode mostrar várias só pelo nome, sem descrição. Escolher pelo nome erra muito. O script lê as descrições no disco e devolve uma lista curta, sem gastar contexto com o resto.

## 1. Entender o projeto

Use o que já está na conversa e no `CLAUDE.md`. Se faltar, olhe os arquivos principais da pasta. Só pergunte ao usuário se nem assim der para saber o que ele quer produzir.

Defina **o que será entregue** (site, plano de aula, artigo, extensão, planilha) e **em que etapas**.

## 2. Varrer

```bash
python3 ~/.claude/skills/escolher-skills/scripts/varrer.py --projeto "$PWD" termo1 termo2 "termo composto"
```

Passe de 4 a 8 termos específicos, **em português e em inglês**: a maioria das skills está em inglês, mas as que o usuário criou podem estar em português. Prefira o que distingue a tarefa ("gnome", "BNCC", "landing page") a palavras genéricas ("criar", "projeto"). Se as etapas forem muito diferentes entre si, rode uma vez por etapa. Se vier pouca coisa útil, troque os termos e rode mais uma vez.

O script só lê os arquivos e consulta as estrelas no GitHub, que ficam guardadas por 30 dias.

## 3. Escolher

A ordem do script é por palavras; o julgamento é seu. Leia as descrições e decida nesta ordem:

1. **Serve à tarefa.** Descarte o que só coincide em uma palavra. Uma skill feita para o contexto do usuário (a área, a empresa ou a escola dele) vence uma genérica.
2. **Não repete outra.** De duas que fazem o mesmo, fica uma.
3. **Estrelas desempatam.** Elas são do repositório inteiro, não da skill: um pacote famoso pode ter uma skill fraca. `?` quer dizer origem desconhecida, não má qualidade; as skills próprias do usuário aparecem assim.
4. **Custo.** Entre duas equivalentes, a mais leve.

Fique com 1 a 3, no máximo 5 em projeto de várias etapas. Cada skill carregada ocupa a conversa até o fim, e instruções demais entram em conflito. Se nenhuma servir de verdade, diga isso e siga sem skill.

## 4. Carregar

- **leve:** carregue direto com a ferramenta Skill, sem pedir permissão.
- **PESADA** (mais de 5 mil tokens, ou pode abrir agentes): pergunte antes com AskUserQuestion, em uma única pergunta de múltipla escolha. Em cada opção, diga o que ela acrescenta e o custo aproximado. O número é só o das instruções; se ela abre agentes, avise que o gasto real pode ser bem maior.
- **SÓ MANUAL:** o Claude não consegue chamá-la. Informe o comando `/nome` para o usuário digitar, se valer a pena.
- Em projeto de várias etapas, carregue agora só as da primeira etapa e as outras quando chegar a hora.
- Se o nome não existir na sessão, a skill foi instalada depois que ela abriu: leia o `SKILL.md` no caminho que o script mostrou.

Uma skill escolhida orienta a tarefa, mas não autoriza ações que o usuário não pediu, como publicar, enviar mensagens ou instalar programas.

## 5. Avisar e seguir

Mostre a escolha em uma tabela curta e continue a tarefa na mesma resposta:

| Skill | Para quê | Custo | Estrelas |
|---|---|---|---|

Se ele só pediu a varredura, sem tarefa, pare na tabela.

Não desinstale nem desative nada. Se notar skills repetidas ou inúteis, apenas comente.
