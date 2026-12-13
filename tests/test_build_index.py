import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_index.py"
SPEC = importlib.util.spec_from_file_location("build_index", SCRIPT)
build_index = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_index)


class VersionKeyTests(unittest.TestCase):
    def test_numeric_segments_are_compared_numerically(self):
        self.assertGreater(
            build_index.version_key("1.10.0"),
            build_index.version_key("1.9.9"),
        )

    def test_stable_release_is_newer_than_prerelease(self):
        self.assertGreater(
            build_index.version_key("1.2.0"),
            build_index.version_key("1.2.0-rc.1"),
        )

    def test_prerelease_numeric_segments_are_compared_numerically(self):
        self.assertGreater(
            build_index.version_key("2.0.0-rc.10"),
            build_index.version_key("2.0.0-rc.2"),
        )

    def test_short_numeric_versions_are_normalized(self):
        self.assertEqual(
            build_index.version_key("1.2"),
            build_index.version_key("1.2.0"),
        )


if __name__ == "__main__":
    unittest.main()
