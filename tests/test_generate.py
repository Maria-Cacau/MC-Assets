import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
from fontTools.fontBuilder import FontBuilder

ROOT = Path(__file__).resolve().parent.parent
GENERATE = ROOT / "scripts" / "generate.py"

_spec = importlib.util.spec_from_file_location("maria_cacau_assets_generate_script", GENERATE)
generate = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = generate
_spec.loader.exec_module(generate)


def write_font(path: Path, family: str, typographic: str | None = None) -> None:
    """Writes a minimal valid TTF whose name table carries the given family."""
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder([".notdef"])
    builder.setupCharacterMap({})
    builder.setupGlyf({".notdef": _empty_glyph()})
    builder.setupHorizontalMetrics({".notdef": (500, 0)})
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    names = {"familyName": family, "styleName": "Regular"}
    if typographic:
        names["typographicFamily"] = typographic
    builder.setupNameTable(names)
    builder.setupOS2()
    builder.setupPost()
    path.parent.mkdir(parents=True, exist_ok=True)
    builder.save(path)


def _empty_glyph():
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    return TTGlyphPen(None).glyph()


@pytest.fixture
def make_resources(tmp_path):
    """Builds a resources tree: images, fonts={family_folder: font family name}, svgs."""

    def build(images=(), fonts=None, svgs=()):
        root = tmp_path / "resources"
        for name in images:
            (root / "assets").mkdir(parents=True, exist_ok=True)
            (root / "assets" / name).write_bytes(b"x")
        for folder, family in (fonts or {}).items():
            write_font(root / "fonts" / folder / f"{folder}.ttf", family)
            (root / "fonts" / folder / "OFL.txt").write_text("license")
        for name in svgs:
            (root / "svg").mkdir(parents=True, exist_ok=True)
            (root / "svg" / name).write_text("<svg/>")
        root.mkdir(exist_ok=True)
        return root

    return build


def cases(catalog, kind):
    return {e["case"] for e in catalog if e["kind"] == kind}


def test_image_case_is_upper_snake_of_the_stem(make_resources):
    catalog = generate.scan(make_resources(images=["arrow-left.png", "logo.png"]))
    assert cases(catalog, "image") == {"ARROW_LEFT", "LOGO"}
    arrow = next(e for e in catalog if e["case"] == "ARROW_LEFT")
    assert arrow == {
        "kind": "image",
        "name": "arrow-left",
        "case": "ARROW_LEFT",
        "path": "assets/arrow-left.png",
    }


def test_shared_stem_appends_the_extension_to_every_file(make_resources):
    catalog = generate.scan(
        make_resources(images=["logo-icone.png", "logo-icone.ico", "logo-icone.icns", "other.png"])
    )
    assert cases(catalog, "image") == {
        "LOGO_ICONE_PNG",
        "LOGO_ICONE_ICO",
        "LOGO_ICONE_ICNS",
        "OTHER",
    }
    assert {e["name"] for e in catalog if e["case"].startswith("LOGO")} == {"logo-icone"}


def test_collision_after_conversion_raises(make_resources):
    root = make_resources(images=["a-b.png", "a_b.png"])
    with pytest.raises(generate.CatalogError, match="A_B"):
        generate.scan(root)


@pytest.mark.parametrize("filename", ["1-icon.png", "ícone.png", "with space.png"])
def test_invalid_identifier_raises(make_resources, filename):
    with pytest.raises(generate.CatalogError, match="valid identifier"):
        generate.scan(make_resources(images=[filename]))


def test_font_family_is_read_from_the_name_table(make_resources):
    catalog = generate.scan(make_resources(fonts={"my-font": "My Font Family"}))
    (font,) = catalog
    assert font["kind"] == "font"
    assert font["case"] == "MY_FONT"
    assert font["name"] == "my-font"
    assert font["family"] == "My Font Family"
    assert font["path"] == "fonts/my-font/my-font.ttf"


def test_license_files_are_ignored(make_resources):
    catalog = generate.scan(make_resources(fonts={"my-font": "My Font"}))
    assert [e["path"] for e in catalog] == ["fonts/my-font/my-font.ttf"]


def test_font_folder_without_font_file_raises(make_resources):
    root = make_resources()
    (root / "fonts" / "empty").mkdir(parents=True)
    (root / "fonts" / "empty" / "OFL.txt").write_text("license")
    with pytest.raises(generate.CatalogError, match="exactly one font file"):
        generate.scan(root)


def test_svg_is_not_cataloged(make_resources):
    catalog = generate.scan(make_resources(images=["logo.png"], svgs=["plus.svg"]))
    assert [e["path"] for e in catalog] == ["assets/logo.png"]


def test_font_and_image_with_same_stem_do_not_collide(make_resources):
    catalog = generate.scan(make_resources(images=["mc-icons.png"], fonts={"mc-icons": "mc-icons"}))
    assert sorted(e["case"] for e in catalog) == ["MC_ICONS", "MC_ICONS"]


def test_render_python_is_valid_and_lists_every_member(make_resources):
    catalog = generate.scan(make_resources(images=["a.png"], fonts={"f": "F"}))
    source = generate.render_python(catalog)
    compile(source, "_generated.py", "exec")
    assert "class MCImage(ImageResource):" in source
    assert "A = ('a', 'assets/a.png')" in source
    assert "F = ('f', 'fonts/f/f.ttf', 'F')" in source


def test_render_python_without_members_keeps_the_classes():
    source = generate.render_python([])
    assert "class MCImage(ImageResource):\n    pass" in source
    assert "class MCFont(FontResource):\n    pass" in source


def test_cli_json_prints_the_catalog(make_resources):
    root = make_resources(images=["a.png"])
    result = subprocess.run(
        [sys.executable, str(GENERATE), "--resources", str(root), "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(result.stdout) == generate.scan(root)


def test_cli_writes_the_python_module(make_resources, tmp_path):
    root = make_resources(images=["a.png"], fonts={"f": "F"})
    output = tmp_path / "_generated.py"
    subprocess.run(
        [sys.executable, str(GENERATE), "--resources", str(root), "--language", "python", "--output", str(output)],
        check=True,
    )
    assert output.read_text() == generate.render_python(generate.scan(root))


def test_cli_reports_errors_with_exit_code(make_resources):
    root = make_resources(images=["a-b.png", "a_b.png"])
    result = subprocess.run(
        [sys.executable, str(GENERATE), "--json", "--resources", str(root)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "A_B" in result.stderr


def test_cli_defaults_generate_the_repository_module(tmp_path):
    result = subprocess.run(
        [sys.executable, str(GENERATE), "--json"], capture_output=True, text=True, check=True
    )
    assert any(e["case"] == "LOGO_ICONE_PNG" for e in json.loads(result.stdout))


def test_cli_rejects_unknown_language(make_resources):
    result = subprocess.run(
        [sys.executable, str(GENERATE), "--resources", str(make_resources()), "--language", "swift"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "unknown language 'swift'" in result.stderr
