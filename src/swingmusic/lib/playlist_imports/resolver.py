"""
Resolves filesystem paths in an imported playlist to track hashes,
using the in-memory TrackStore.
"""

from dataclasses import dataclass

from swingmusic.store.tracks import TrackStore


@dataclass
class ResolveResult:
    trackhashes: list[str]
    unmatched: int


def resolve_paths(paths: list[str]) -> ResolveResult:
    if not paths:
        return ResolveResult(trackhashes=[], unmatched=0)

    tracks = TrackStore.get_tracks_by_filepaths(paths)

    by_path: dict[str, str] = {}
    for track in tracks:
        by_path.setdefault(track.filepath, track.trackhash)

    trackhashes: list[str] = []
    unmatched = 0
    for path in paths:
        trackhash = by_path.get(path)
        if trackhash is None:
            unmatched += 1
            continue
        trackhashes.append(trackhash)

    return ResolveResult(trackhashes=trackhashes, unmatched=unmatched)
