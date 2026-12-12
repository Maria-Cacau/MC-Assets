"""Base classes of the generated enums."""

from enum import Enum
from importlib import resources
from pathlib import Path

_PACKAGED = "resources"
# Editable installs map the package to src/, where the packaged copy is absent:
# fall back to the repository's resources/ folder (src/maria_cacau_assets/ -> repo root).
_REPOSITORY = Path(__file__).resolve().parents[2] / "resources"


class Resource(Enum):
    """A file under ``resources/``; the enum value is ``(asset_name, relative_path)``."""

    def __init__(self, asset_name: str, relative_path: str, *_extra: str):
        self.asset_name = asset_name
        self._relative_path = relative_path

    def path(self) -> Path:
        """Filesystem path of the file (wheel install or repository checkout)."""
        packaged = resources.files("maria_cacau_assets").joinpath(_PACKAGED, self._relative_path)
        if packaged.is_file():
            return Path(str(packaged))
        return _REPOSITORY / self._relative_path

    def read_bytes(self) -> bytes:
        return self.path().read_bytes()


class ImageResource(Resource):
    """Base of ``MCImage``."""


class FontResource(Resource):
    """Base of ``MCFont``; the third value is the family name Qt registers."""

    def __init__(self, asset_name: str, relative_path: str, family: str):
        super().__init__(asset_name, relative_path)
        self.family = family
