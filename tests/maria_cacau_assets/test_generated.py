from pathlib import Path

import pytest

import maria_cacau_assets
from maria_cacau_assets import MCFont, MCImage

ROOT = Path(__file__).resolve().parents[2]
RESOURCES = ROOT / "resources"


def test_version_comes_from_the_package_metadata():
    assert maria_cacau_assets.__version__


@pytest.mark.parametrize("member", [*MCImage, *MCFont], ids=lambda m: str(m))
def test_every_member_resolves_to_its_file(member):
    path = member.path()
    assert path.is_file()
    assert member.read_bytes() == path.read_bytes()
    assert path.read_bytes() == (RESOURCES / member._relative_path).read_bytes()


def test_asset_name_is_the_file_stem():
    assert MCImage.LOGO_ICONE_PNG.asset_name == "logo-icone"
    assert MCFont.CASCADIA_CODE.asset_name == "cascadia-code"


@pytest.mark.parametrize("font", list(MCFont), ids=lambda m: m.name)
def test_font_family_is_not_empty(font):
    assert font.family


def test_font_families():
    assert MCFont.CASCADIA_CODE.family == "Cascadia Code"
    assert MCFont.MC_ICONS.family == "mc-icons"


def test_every_resource_file_is_covered():
    images = {m._relative_path for m in MCImage}
    fonts = {m._relative_path for m in MCFont}
    assert images == {f"assets/{p.name}" for p in (RESOURCES / "assets").iterdir()}
    assert len(fonts) == len(list((RESOURCES / "fonts").iterdir()))


def test_path_falls_back_to_the_repository_when_not_packaged(monkeypatch):
    from maria_cacau_assets import _resource

    monkeypatch.setattr(_resource, "_PACKAGED", "missing-folder")
    assert MCImage.LOGO_ICONE_PNG.path() == _resource._REPOSITORY / "assets" / "logo-icone.png"
