# Playlist imports

`POST /playlists/import` accepts an exported playlist file and creates the
playlists it describes. Currently only iTunes / Apple Music `Library.xml`
exports are supported (`format=library.xml`); see issues
[#106](https://github.com/swingmx/swingmusic/issues/106) and
[#455](https://github.com/swingmx/swingmusic/issues/455) for context.

The endpoint takes a multipart form:

| Field                | Required | Notes                                                  |
| -------------------- | -------- | ------------------------------------------------------ |
| `file`               | yes      | The exported file.                                     |
| `format`             | yes      | Importer key, e.g. `library.xml`.                      |
| `apple_prefix`       | no       | Path prefix in the file to strip during import.        |
| `swingmusic_prefix`  | no       | Path prefix to substitute in place of `apple_prefix`.  |

When both prefixes are set, paths whose start matches `apple_prefix` are
rewritten to begin with `swingmusic_prefix` before they are looked up in
the track store. This is how an iTunes export referencing
`/Users/me/Music/...` becomes `/music/...` for a containerised swingmusic.

The response summarises what happened:

```json
{
  "created": [{"id": 42, "name": "Driving", "trackcount": 28}],
  "skipped": [{"name": "Old Mix", "reason": "exists"}],
  "unmatched": 3
}
```

Skipped reasons: `exists` (a playlist of that name already exists for the
user), `no_tracks_matched` (none of the file paths resolved against the
library), `create_failed`.

## Adding a new format

Importers live under `src/swingmusic/lib/playlist_imports/`. Subclass
`BaseImporter`, set a unique `name`, implement `parse`, and decorate with
`@register`. Make sure the new module is imported somewhere that runs at
startup — `src/swingmusic/api/playlist.py` imports each importer module
explicitly for this reason.
