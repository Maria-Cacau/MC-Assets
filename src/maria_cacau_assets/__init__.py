"""Assets of the Maria Cacau app: images and fonts as typed enums."""

from importlib.metadata import version

from maria_cacau_assets._generated import MCFont, MCImage

__all__ = ["MCFont", "MCImage", "__version__"]
__version__ = version("maria-cacau-assets")
