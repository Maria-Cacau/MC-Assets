# MC-Assets — instruções pra IA

- **O que é:** repositório central dos assets da Maria Cacau (SVGs, imagens, fontes), consumido pelos apps com a versão travada.
- **Público:** só entra fonte cuja licença permite redistribuição.

## Regras

- README e textos do repo em **português**; PR na língua dos PRs da Maria Cacau (skill `git-flow`).
- Pastas em `resources/` (fonte única): `svg/` (só guardado), `assets/` (enum `MCImage`), `fonts/<família>/` (enum `MCFont`). A versão vem da tag (`x.y.z`, sem prefixo; hatch-vcs, nenhuma versão em arquivo).

## Pacote Python (`maria-cacau-assets`, import `maria_cacau_assets`)

- Layout `src/maria_cacau_assets/`; build hatchling + hatch-vcs, igual ao MC-DesignSystem. `resources/` entra no wheel como `maria_cacau_assets/resources/` via `force-include`.
- `src/maria_cacau_assets/_generated.py` (enums) é **gerado e não é commitado** (`.gitignore`; listado em `artifacts` no pyproject para entrar no wheel/sdist). **Não há hook de build.** O gerador é o `scripts/generate.py` na raiz; o comando é um só, local e no CI: `python scripts/generate.py --language python` (padrões: `--resources resources`, saída `src/maria_cacau_assets/_generated.py`). O CI roda como passo explícito antes de testes/build. `fonttools` está no extra `test`; nunca no runtime.
- `scripts/generate.py`: `scan(resources_dir)` (catálogo neutro de linguagem: kind, name, case, path, family), `render_python(catalog)` e `--json`. Um futuro `render_swift` usa o mesmo catálogo. Linguagem desconhecida dá erro claro.
- Nome do case: stem kebab-case em UPPER_SNAKE; se dois arquivos do mesmo enum têm o mesmo stem, todos ganham a extensão (`LOGO_ICONE_PNG`). Outra colisão ou identificador inválido faz o gerador falhar (quebra o build).
- Novo asset: soltar o arquivo em `resources/` e rodar `python scripts/generate.py --language python`; nunca editar `_generated.py`.
- Sem dependência do Qt: o pacote só entrega caminho e bytes. No app: `QFontDatabase.addApplicationFont(str(MCFont.CASCADIA_CODE.path()))`.
- `path()` usa `importlib.resources`; em install editable o pacote vem de `src/` (sem a cópia empacotada) e cai para o `resources/` do repo.
- Testes: `pip install -e ".[test]"`, `python scripts/generate.py --language python` e `pytest` (assumem `_generated.py` existente; `tests/test_generate.py` testa o gerador). O e2e, marcado `slow`, roda o `scripts/generate.py`, builda o wheel e instala em venv temporário; `-m "not slow"` pula.
