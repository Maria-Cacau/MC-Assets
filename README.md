# MC-Assets

Central home of the Maria Cacau assets: SVGs, images and fonts, shared by every app (Python today,
Swift later).

## Install

```bash
pip install maria-cacau-assets
```

The version is the git tag (`x.y.z`). The wheel carries `resources/` inside the package and has no
runtime dependency.

## Usage

```python
from PyQt6.QtGui import QFontDatabase
from maria_cacau_assets import MCFont, MCImage

MCImage.LOGO_ICONE_PNG.path()          # pathlib.Path to the file
MCImage.LOGO_ICONE_PNG.read_bytes()    # file content
MCImage.LOGO_ICONE_PNG.asset_name      # "logo-icone"

QFontDatabase.addApplicationFont(str(MCFont.CASCADIA_CODE.path()))
MCFont.CASCADIA_CODE.family            # "Cascadia Code", the name Qt registers
```

`MCImage` has one member per file in `resources/assets/`; `MCFont` has one per family folder in
`resources/fonts/<family>/` (license files are ignored). SVGs in `resources/svg/` ship in the wheel
but have no enum. The core has no Qt dependency: it only hands out paths and bytes.

### How cases are named

The file stem in kebab-case becomes UPPER_SNAKE: `arrow-left` is `ARROW_LEFT`. When two files of the
same enum share a stem, the extension is appended to each of them: `logo-icone.png`, `.ico` and
`.icns` are `LOGO_ICONE_PNG`, `LOGO_ICONE_ICO` and `LOGO_ICONE_ICNS`. A stem with no twin has no
extension. Any other collision, or a name that is not a valid identifier after the conversion, fails
the build with a clear message.

## Layout

| Folder | Content |
|---|---|
| `resources/svg/` | Vector icons and illustrations (stored only) |
| `resources/assets/` | Raster images and app icons (`MCImage`) |
| `resources/fonts/` | One folder per font family (`MCFont`); only fonts whose license allows redistribution: this repository is public |
| `src/maria_cacau_assets/` | The package |

`resources/` is the single source of truth: `force-include` ships it as `maria_cacau_assets/resources/` in the
wheel.

## How it is built

`src/maria_cacau_assets/_generated.py` (the enums) is **generated and not committed**: run
`python scripts/generate.py --language python` (CI runs exactly that, as an explicit step before the tests and the
build). The build itself (hatchling + hatch-vcs) has no hook and `maria-cacau-assets` has no runtime
dependency; `fonttools`, used by `scripts/generate.py` to read each font's family name, is in the `test` extra.

The generator is split in two steps so other languages can reuse it: `scan(resources_dir)` returns a
language-neutral catalog (kind, logical name, case name, relative path and, for fonts, the family),
and `render_python(catalog)` writes the module. `python scripts/generate.py --json` prints the catalog.

**Cross-language contract:** the same catalog will feed a future Swift module with the same names,
exposing `path()`, `readBytes()` and `family`.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[test]"
python scripts/generate.py --language python
pytest                       # add -m "not slow" to skip the wheel build/install tests
```

The slow end-to-end test runs `scripts/generate.py` itself.
An editable install resolves `path()` to the repository's `resources/` folder; an installed wheel
resolves it to the packaged copy.

### Git flow

Trunk-based: short branches from `main`, squash merge with the PR title. The title carries the release
type and drives the version: `[KTK-1][MINOR] Feature - Assets: text`
(`MAJOR | MINOR | PATCH | NONE`, or the `no-version` label). Every PR links its evidence.
CI and release come from [Maria-Cacau-Actions](https://github.com/Maria-Cacau/Maria-Cacau-Actions).
