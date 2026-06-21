"""
Importer for iTunes / Apple Music `Library.xml` exports.
"""

import plistlib
from typing import IO
from urllib.parse import unquote, urlparse

from swingmusic.lib.playlist_imports import register
from swingmusic.lib.playlist_imports.base import (
    BaseImporter,
    ImportResult,
    PlaylistPaths,
)


# Auto-generated playlists Apple/iTunes adds to every library export.
# We never want to import these as user playlists.
_SYSTEM_PLAYLISTS = {
    "Library",
    "Music",
    "Downloaded",
    "Movies",
    "TV Shows",
    "Podcasts",
    "Audiobooks",
    "Books",
    "Voice Memos",
    "Purchased",
    "Home Videos",
}


@register
class LibraryXMLImporter(BaseImporter):
    name = "library.xml"

    def parse(
        self,
        file: IO[bytes],
        prefix_map: tuple[str, str] | None = None,
    ) -> ImportResult:
        data = plistlib.load(file)
        tracks = data.get("Tracks", {})
        playlists = data.get("Playlists", [])

        result = ImportResult()
        for pl in playlists:
            if _is_skippable(pl):
                continue

            paths: list[str] = []
            for item in pl.get("Playlist Items", []):
                track_id = item.get("Track ID")
                if track_id is None:
                    continue

                track = tracks.get(str(track_id))
                if track is None:
                    continue

                location = track.get("Location")
                if not location:
                    continue

                path = _location_to_path(location, prefix_map)
                if path is not None:
                    paths.append(path)

            if paths:
                result.playlists.append(PlaylistPaths(name=pl["Name"], paths=paths))

        return result


def _is_skippable(playlist: dict) -> bool:
    if playlist.get("Master") or playlist.get("Visible") is False:
        return True

    # Smart and genius playlists carry these keys; we can't faithfully
    # recreate either, so skip them.
    if "Smart Info" in playlist or "Genius Track ID" in playlist:
        return True

    return playlist.get("Name") in _SYSTEM_PLAYLISTS


def _location_to_path(
    location: str,
    prefix_map: tuple[str, str] | None,
) -> str | None:
    parsed = urlparse(location)
    if parsed.scheme and parsed.scheme != "file":
        return None

    path = unquote(parsed.path) if parsed.scheme == "file" else unquote(location)

    if prefix_map is not None:
        old, new = prefix_map
        if old and path.startswith(old):
            path = new + path[len(old):]

    return path
