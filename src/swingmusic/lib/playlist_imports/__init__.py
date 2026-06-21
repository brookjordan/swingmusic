"""
Registry of playlist importers, keyed by format name.
"""

from swingmusic.lib.playlist_imports.base import (
    BaseImporter,
    ImportResult,
    PlaylistPaths,
)

_importers: dict[str, type[BaseImporter]] = {}


def register(importer_cls: type[BaseImporter]) -> type[BaseImporter]:
    _importers[importer_cls.name] = importer_cls
    return importer_cls


def get_importer(name: str) -> type[BaseImporter] | None:
    return _importers.get(name)


def available_formats() -> list[str]:
    return sorted(_importers)


__all__ = [
    "BaseImporter",
    "ImportResult",
    "PlaylistPaths",
    "available_formats",
    "get_importer",
    "register",
]
