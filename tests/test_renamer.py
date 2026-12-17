import tempfile
import unittest
from pathlib import Path

try:
    import _bootstrap  # noqa: F401
except ImportError:  # pytest imports tests as a package
    from tests import _bootstrap  # noqa: F401
from file_automation.renamer import rename_files


class RenamerTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, name, content="x"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def test_dry_run_is_default_and_moves_nothing(self):
        self._write("a.pdf")
        self._write("b.pdf")
        results = rename_files(self.root, "invoice-{n}")
        self.assertEqual([r["action"] for r in results], ["would_rename", "would_rename"])
        self.assertTrue((self.root / "a.pdf").exists())
        self.assertFalse((self.root / "invoice-001.pdf").exists())

    def test_pattern_sequence_and_padding(self):
        self._write("a.pdf")
        self._write("b.pdf")
        rename_files(self.root, "invoice-{n}", start=7, padding=2, dry_run=False)
        self.assertTrue((self.root / "invoice-07.pdf").exists())
        self.assertTrue((self.root / "invoice-08.pdf").exists())

    def test_pattern_name_and_ext_placeholders(self):
        self._write("Report.pdf")
        results = rename_files(self.root, "{name}_final.{ext}", dry_run=False)
        self.assertEqual(Path(results[0]["destination"]).name, "Report_final.pdf")
        self.assertTrue((self.root / "Report_final.pdf").exists())

    def test_collision_never_overwrites(self):
        self._write("invoice-001.pdf", "original")
        self._write("scan.pdf", "scanned")
        results = rename_files(
            self.root, "invoice-{n}", extensions=[".pdf"], dry_run=False
        )
        self.assertEqual((self.root / "invoice-001.pdf").read_text(), "original")
        # The already-correctly-named file is left alone; the scan takes the
        # next number. Nothing is overwritten or lost.
        self.assertEqual((self.root / "invoice-002.pdf").read_text(), "scanned")
        contents = sorted(p.read_text() for p in self.root.glob("*.pdf"))
        self.assertEqual(contents, ["original", "scanned"])

    def test_planned_collision_gets_suffix(self):
        self._write("a.txt", "a")
        self._write("b.txt", "b")
        results = rename_files(self.root, "same", dry_run=False)
        names = sorted(Path(r["destination"]).name for r in results)
        self.assertEqual(names, ["same.txt", "same_1.txt"])
        self.assertTrue(any(r["collision_resolved"] for r in results))
        self.assertEqual(sorted(p.read_text() for p in self.root.glob("*.txt")), ["a", "b"])

    def test_find_replace_and_case(self):
        self._write("IMG_2024 photo.JPG")
        rename_files(self.root, find="IMG_", replace="holiday-", case="lower", dry_run=False)
        self.assertTrue((self.root / "holiday-2024 photo.JPG").exists())

    def test_regex_replace(self):
        self._write("scan 001 final.pdf")
        rename_files(self.root, find=r"\s+", replace="_", use_regex=True, dry_run=False)
        self.assertTrue((self.root / "scan_001_final.pdf").exists())

    def test_prefix_suffix_with_number(self):
        self._write("notes.txt")
        rename_files(self.root, prefix="{n}-", suffix="-v2", dry_run=False)
        self.assertTrue((self.root / "001-notes-v2.txt").exists())

    def test_unchanged_is_skipped(self):
        self._write("already.txt")
        results = rename_files(self.root, "{name}", dry_run=False)
        self.assertEqual(results[0]["action"], "skipped_unchanged")
        self.assertTrue((self.root / "already.txt").exists())

    def test_extensions_filter(self):
        self._write("a.pdf")
        self._write("b.jpg")
        results = rename_files(self.root, "doc-{n}", extensions=["pdf"], dry_run=False)
        self.assertEqual(len(results), 1)
        self.assertTrue((self.root / "b.jpg").exists())

    def test_recursive_keeps_files_in_their_folder(self):
        self._write("sub/inner.pdf")
        rename_files(self.root, "renamed-{n}", recursive=True, dry_run=False)
        self.assertTrue((self.root / "sub" / "renamed-001.pdf").exists())

    def test_unsafe_patterns_rejected(self):
        self._write("a.txt")
        for bad in ("../escape-{n}", "sub/name-{n}", "..", ""):
            with self.assertRaises(ValueError, msg=bad):
                rename_files(self.root, bad)
        with self.assertRaises(ValueError):
            rename_files(self.root, prefix="../")
        self.assertTrue((self.root / "a.txt").exists())

    def test_windows_reserved_names_rejected(self):
        self._write("a.txt")
        for bad in ("CON", "aux.{ext}", "Com1", "lpt9", "nul"):
            with self.assertRaises(ValueError, msg=bad):
                rename_files(self.root, bad)
        self.assertTrue((self.root / "a.txt").exists())

    def test_windows_illegal_characters_and_trailing_dot_rejected(self):
        # Extensionless, so "report." / "report " really end the name
        # (with an extension appended they would not be trailing).
        self._write("scan")
        for bad in ("invoice:{n}", "what?", 'say "hi"', "report.", "report "):
            with self.assertRaises(ValueError, msg=bad):
                rename_files(self.root, bad)
        self.assertTrue((self.root / "scan").exists())

    def test_lookalike_names_still_allowed(self):
        self._write("a.txt")
        for good in ("console", "auxiliary", "com10", "con-2026"):
            results = rename_files(self.root, good)
            self.assertEqual(Path(results[0]["destination"]).name, f"{good}.txt")

    def test_no_operation_rejected(self):
        self._write("a.txt")
        with self.assertRaises(ValueError):
            rename_files(self.root)

    def test_missing_directory(self):
        with self.assertRaises(FileNotFoundError):
            rename_files(self.root / "nope", "x-{n}")


if __name__ == "__main__":
    unittest.main()
