"""Generates the typed catalog of the assets found under a ``resources/`` folder.

``scan`` reads the folder and returns a language-neutral catalog (plain dicts);
``render_python`` turns that catalog into the ``_generated.py`` module. Other
languages render the same catalog, so every platform exposes the same names.

    python scripts/generate.py --language python
    python scripts/generate.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from fontTools.ttLib import TTFont

IMAGES_FOLDER = "assets"
FONTS_FOLDER = "fonts"
FONT_SUFFIXES = {".ttf", ".otf", ".ttc"}
CASE_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]*$")


class CatalogError(Exception):
    """The resources folder cannot be turned into a valid catalog."""


def scan(resources_dir: Path) -> list[dict]:
    """Returns the catalog: one entry per image and per font family.

    Each entry has ``kind`` ("image" or "font"), ``name`` (file stem),
    ``case`` (enum member name), ``path`` (POSIX path relative to
    ``resources_dir``) and, for fonts, ``family`` (name from the font file).
    """
    resources_dir = Path(resources_dir)
    entries = _scan_images(resources_dir) + _scan_fonts(resources_dir)
    for kind in ("image", "font"):
        _assign_cases([entry for entry in entries if entry["kind"] == kind])
    return entries


def _scan_images(resources_dir: Path) -> list[dict]:
    folder = resources_dir / IMAGES_FOLDER
    if not folder.is_dir():
        return []
    return [
        _entry("image", path, resources_dir)
        for path in sorted(folder.iterdir())
        if path.is_file() and not path.name.startswith(".")
    ]


def _scan_fonts(resources_dir: Path) -> list[dict]:
    folder = resources_dir / FONTS_FOLDER
    if not folder.is_dir():
        return []
    entries = []
    for family_dir in sorted(p for p in folder.iterdir() if p.is_dir()):
        font_files = sorted(
            p for p in family_dir.iterdir() if p.suffix.lower() in FONT_SUFFIXES
        )
        if len(font_files) != 1:
            raise CatalogError(
                f"{family_dir}: expected exactly one font file "
                f"({', '.join(sorted(FONT_SUFFIXES))}), found {len(font_files)}"
            )
        entry = _entry("font", font_files[0], resources_dir)
        entry["family"] = _read_family(font_files[0])
        entries.append(entry)
    return entries


def _entry(kind: str, path: Path, resources_dir: Path) -> dict:
    return {
        "kind": kind,
        "name": path.stem,
        "case": "",
        "path": path.relative_to(resources_dir).as_posix(),
    }


def _read_family(font_file: Path) -> str:
    """Family name as Qt registers it: typographic (16) or legacy (1) name."""
    names = TTFont(font_file, fontNumber=0)["name"]
    family = names.getDebugName(16) or names.getDebugName(1)
    if not family:
        raise CatalogError(f"{font_file}: the font has no family name")
    return family


def _assign_cases(entries: list[dict]) -> None:
    """Sets ``case``: stem in UPPER_SNAKE, plus the extension when stems repeat."""
    stems = Counter(entry["name"] for entry in entries)
    for entry in entries:
        case = entry["name"].upper().replace("-", "_")
        if stems[entry["name"]] > 1:
            case += "_" + Path(entry["path"]).suffix.lstrip(".").upper()
        if not CASE_PATTERN.match(case):
            raise CatalogError(
                f"{entry['path']}: '{entry['name']}' does not convert to a valid "
                f"identifier (got '{case}')"
            )
        entry["case"] = case
    cases = Counter(entry["case"] for entry in entries)
    for case, count in cases.items():
        if count > 1:
            paths = ", ".join(e["path"] for e in entries if e["case"] == case)
            raise CatalogError(f"case '{case}' is produced by more than one file: {paths}")


def render_python(catalog: list[dict]) -> str:
    """Renders the catalog as the source of ``maria_cacau_assets/_generated.py``."""
    lines = [
        '"""Generated from resources/ by the assets generator. Do not edit."""',
        "",
        "from maria_cacau_assets._resource import FontResource, ImageResource",
    ]
    for class_name, base, kind in (
        ("MCImage", "ImageResource", "image"),
        ("MCFont", "FontResource", "font"),
    ):
        lines += ["", "", f"class {class_name}({base}):"]
        members = [entry for entry in catalog if entry["kind"] == kind]
        if not members:
            lines.append("    pass")
        for entry in members:
            values = [entry["name"], entry["path"]]
            if kind == "font":
                values.append(entry["family"])
            lines.append(f"    {entry['case']} = {tuple(values)!r}")
    return "\n".join(lines) + "\n"


RENDERERS = {"python": render_python}


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUTS = {"python": ROOT / "src" / "maria_cacau_assets" / "_generated.py"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--resources", type=Path, default=ROOT / "resources")
    parser.add_argument("--json", action="store_true", help="print the catalog as JSON")
    parser.add_argument("--language", default="python", help=f"one of: {', '.join(RENDERERS)}")
    parser.add_argument("--output", type=Path, help="file to write (default depends on the language)")
    args = parser.parse_args(argv)
    if args.language not in RENDERERS:
        parser.error(f"unknown language '{args.language}' (available: {', '.join(RENDERERS)})")
    try:
        catalog = scan(args.resources)
    except CatalogError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(catalog, indent=2, ensure_ascii=False))
    else:
        output = args.output or DEFAULT_OUTPUTS[args.language]
        output.write_text(RENDERERS[args.language](catalog), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
