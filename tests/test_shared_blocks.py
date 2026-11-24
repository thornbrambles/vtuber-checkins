import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sync_config", ROOT / "tools/sync-config.py")
sync_config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_config)


class SharedLeaderboardBlockTests(unittest.TestCase):
    def test_every_copy_matches_the_canonical_source(self):
        canonical = sync_config.SHARED_SOURCE.read_text(encoding="utf-8")
        for name in sync_config.SHARED_ACTIONS:
            text = (ROOT / "src/actions" / name).read_text(encoding="utf-8")
            match = sync_config.SHARED_RE.search(text)
            self.assertIsNotNone(match, name)
            self.assertEqual(match.group(0).rstrip("\n"), canonical.rstrip("\n"), name)

    def test_publishers_use_the_shared_builder(self):
        for name in sync_config.SHARED_ACTIONS:
            text = (ROOT / "src/actions" / name).read_text(encoding="utf-8")
            self.assertIn("BuildLeaderboard(", text, name)
            self.assertEqual(text.count("private class Rank"), 1, name)

    def test_release_bundle_ships_the_shared_source(self):
        package = (ROOT / "tools/package-release.py").read_text(encoding="utf-8")
        self.assertIn('"src/shared"', package)


if __name__ == "__main__":
    unittest.main()
