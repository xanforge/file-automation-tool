import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import _bootstrap  # noqa: F401
except ImportError:  # pytest imports tests as a package
    from tests import _bootstrap  # noqa: F401
from file_automation import duplicates
from file_automation.duplicates import calculate_file_hash, find_duplicates


class DuplicatesTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_finds_identical_content_across_folders(self):
        (self.root / "a.txt").write_text("same content")
        nested = self.root / "nested"
        nested.mkdir()
        (nested / "b.txt").write_text("same content")
        (self.root / "c.txt").write_text("different!")
        groups = find_duplicates(str(self.root))
        self.assertEqual(len(groups), 1)
        self.assertEqual(
            sorted(Path(p).name for p in groups[0]), ["a.txt", "b.txt"]
        )

    def test_same_size_different_content_not_grouped(self):
        (self.root / "a.txt").write_text("aaaa")
        (self.root / "b.txt").write_text("bbbb")
        self.assertEqual(find_duplicates(str(self.root)), [])

    def test_no_duplicates(self):
        (self.root / "a.txt").write_text("one")
        (self.root / "b.txt").write_text("two two")
        self.assertEqual(find_duplicates(str(self.root)), [])

    def test_hash_is_stable_sha256(self):
        path = self.root / "a.txt"
        path.write_text("hello")
        self.assertEqual(
            calculate_file_hash(path),
            "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
        )

    def test_missing_directory(self):
        with self.assertRaises(FileNotFoundError):
            find_duplicates(str(self.root / "nope"))

    def test_nonpositive_chunk_size_rejected(self):
        # read(0) would hash every file as empty: the whole folder would
        # come back as one giant "duplicate" group.
        path = self.root / "a.txt"
        path.write_text("hello")
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                calculate_file_hash(path, chunk_size=bad)

    def test_file_vanishing_during_hashing_does_not_kill_scan(self):
        (self.root / "a.txt").write_text("same content")
        (self.root / "b.txt").write_text("same content")
        (self.root / "gone.txt").write_text("same content")
        real_hash = duplicates.calculate_file_hash

        def flaky(path, chunk_size=8192):
            if path.name == "gone.txt":
                raise FileNotFoundError(path)
            return real_hash(path, chunk_size)

        with mock.patch.object(duplicates, "calculate_file_hash", flaky):
            groups = find_duplicates(str(self.root))
        self.assertEqual(len(groups), 1)
        self.assertEqual(
            sorted(Path(p).name for p in groups[0]), ["a.txt", "b.txt"]
        )

    def test_unreadable_file_is_skipped_not_fatal(self):
        (self.root / "a.txt").write_text("same content")
        (self.root / "b.txt").write_text("same content")
        (self.root / "locked.txt").write_text("same content")
        real_hash = duplicates.calculate_file_hash

        def flaky(path, chunk_size=8192):
            if path.name == "locked.txt":
                raise PermissionError(path)
            return real_hash(path, chunk_size)

        with mock.patch.object(duplicates, "calculate_file_hash", flaky):
            groups = find_duplicates(str(self.root))
        self.assertEqual(len(groups), 1)
        self.assertEqual(
            sorted(Path(p).name for p in groups[0]), ["a.txt", "b.txt"]
        )


if __name__ == "__main__":
    unittest.main()
