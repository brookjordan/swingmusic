import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from swingmusic.lib.playlist_imports.library_xml import LibraryXMLImporter

FIXTURES = Path(__file__).parent / "fixtures"


class TestLibraryXMLImporter(unittest.TestCase):
    def setUp(self):
        self.importer = LibraryXMLImporter()

    def _parse(self, prefix_map=None):
        with open(FIXTURES / "library_minimal.xml", "rb") as f:
            return self.importer.parse(f, prefix_map=prefix_map)

    def test_skips_master_smart_and_system_playlists(self):
        result = self._parse()
        names = [p.name for p in result.playlists]
        self.assertEqual(names, ["Driving"])

    def test_decodes_url_encoded_paths(self):
        result = self._parse()
        paths = result.playlists[0].paths
        self.assertEqual(
            paths,
            [
                "/Users/me/Music/iTunes/Music/An Artist/Album/01 Song One.mp3",
                "/Users/me/Music/iTunes/Music/An Artist/Album/02 Song Two.mp3",
            ],
        )

    def test_drops_missing_track_ids_and_non_file_locations(self):
        # The "Driving" playlist references track 9999 (no entry in Tracks) and
        # track 1003 (a streaming URL with https scheme). Neither should appear.
        result = self._parse()
        self.assertEqual(len(result.playlists[0].paths), 2)

    def test_prefix_map_rewrites_paths(self):
        result = self._parse(
            prefix_map=("/Users/me/Music/iTunes/Music", "/music")
        )
        self.assertEqual(
            result.playlists[0].paths,
            [
                "/music/An Artist/Album/01 Song One.mp3",
                "/music/An Artist/Album/02 Song Two.mp3",
            ],
        )

    def test_prefix_map_with_non_matching_prefix_leaves_paths_alone(self):
        result = self._parse(prefix_map=("/nope", "/music"))
        self.assertTrue(
            result.playlists[0].paths[0].startswith("/Users/me/Music/")
        )


if __name__ == "__main__":
    unittest.main()
