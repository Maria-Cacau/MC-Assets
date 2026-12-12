"""Generates the enums, builds the real wheel and installs it, as a consumer app would.

It runs ``scripts/generate.py`` first, the same command CI runs.
"""


import subprocess
import sys
import venv
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

pytestmark = pytest.mark.slow

CHECK = """
import maria_cacau_assets
from maria_cacau_assets import MCFont, MCImage

assert maria_cacau_assets.__version__
for member in [*MCImage, *MCFont]:
    path = member.path()
    assert path.is_file(), path
    assert member.read_bytes() == path.read_bytes()
assert MCFont.CASCADIA_CODE.family == "Cascadia Code"
assert MCFont.MC_ICONS.family == "mc-icons"
print(MCImage.LOGO_ICONE_PNG.path())
"""


GENERATED = ROOT / "src" / "maria_cacau_assets" / "_generated.py"


def run(*args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout


def make_venv(path: Path) -> Path:
    venv.create(path, with_pip=True)
    return path / ("Scripts" if sys.platform == "win32" else "bin") / "python"


@pytest.fixture(scope="module", autouse=True)
def generated():
    run(sys.executable, str(ROOT / "scripts" / "generate.py"), "--language", "python", cwd=ROOT)
    assert GENERATED.is_file()


@pytest.fixture(scope="module")
def wheel(tmp_path_factory):
    out = tmp_path_factory.mktemp("dist")
    run(sys.executable, "-m", "build", "--wheel", "--outdir", str(out), str(ROOT), cwd=out)
    return next(out.glob("*.whl"))


def test_wheel_ships_resources_and_generated_module_and_no_runtime_dependency(wheel):
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        metadata = archive.read(next(n for n in names if n.endswith("METADATA"))).decode()
    assert "maria_cacau_assets/_generated.py" in names
    assert "maria_cacau_assets/resources/assets/logo-icone.png" in names
    assert "maria_cacau_assets/resources/fonts/cascadia-code/cascadia-code.ttf" in names
    assert "maria_cacau_assets/resources/svg/plus.svg" in names
    runtime = [l for l in metadata.splitlines() if l.startswith("Requires-Dist") and "extra ==" not in l]
    assert runtime == []


def test_installed_wheel_resolves_packaged_files(wheel, tmp_path):
    python = make_venv(tmp_path / "venv")
    run(python, "-m", "pip", "install", str(wheel), cwd=tmp_path)
    output = run(python, "-I", "-c", CHECK, cwd=tmp_path)
    assert "site-packages" in output and "maria_cacau_assets/resources" in output.replace("\\", "/")


def test_editable_install_falls_back_to_repository_resources(tmp_path):
    python = make_venv(tmp_path / "venv")
    run(python, "-m", "pip", "install", "-e", str(ROOT), cwd=tmp_path)
    output = run(python, "-I", "-c", CHECK, cwd=tmp_path)
    assert output.strip().startswith(str(ROOT.resolve()))
