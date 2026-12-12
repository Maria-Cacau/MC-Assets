# MC-Assets — instruções pra IA

- **O que é:** repositório central dos assets da Maria Cacau (SVGs, imagens, fontes), consumido pelos apps com a versão travada.
- **Público:** só entra fonte cuja licença permite redistribuição.

## Regras

- README e textos do repo em **inglês**; PR na língua dos PRs da Maria Cacau (skill `git-flow`).
- Pastas por tipo: `svg/`, `images/`, `fonts/`. A versão vem da tag (`x.y.z`, sem prefixo).

## Git e entrega

- Trunk-based: branch curta a partir da `main`, **squash** com o título do PR.
- Título: `[KTK-n][MAJOR|MINOR|PATCH|NONE] Tipo - Área: texto` (ou label `no-version`); o `pre-merge` checa título e evidência.
- PR aberto pelo **Kings Agent** quando o trabalho é 100% IA, sempre em draft até estar pronto; o Gui aprova (CODEOWNERS) e mergeia.
- **Nunca mergear com check vermelho ou pendente.**
- Release no push da `main`: tag + GitHub Release com um zip por tipo de asset.
