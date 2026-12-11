import tempfile
import unittest
from pathlib import Path

try:
    import _bootstrap  # noqa: F401
except ImportError:  # pytest imports tests as a package
    from tests import _bootstrap  # noqa: F401
from file_automation.reporter import generate_report, save_report


class ReporterTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_report_counts(self):
        results = [
            {"action": "moved"},
            {"action": "would_move"},
            {"action": "would_move"},
        ]
        groups = [["/x/a.txt", "/x/b.txt"]]
        report = generate_report(str(self.root), results, groups)
        self.assertIn("FILE AUTOMATION REPORT", report)
        self.assertIn("Files processed: 3", report)
        self.assertIn("Files moved: 1", report)
        self.assertIn("Duplicate groups: 1", report)
        self.assertIn("Files involved in duplicates: 2", report)
        self.assertIn("/x/a.txt", report)

    def test_report_defaults_empty(self):
        report = generate_report(str(self.root))
        self.assertIn("Files processed: 0", report)
        self.assertIn("Duplicate groups: 0", report)

    def test_missing_directory(self):
        with self.assertRaises(FileNotFoundError):
            generate_report(str(self.root / "nope"))

    def test_save_report_never_overwrites(self):
        target = self.root / "report.txt"
        first = save_report("first", str(target))
        second = save_report("second", str(target))
        self.assertEqual(Path(first).name, "report.txt")
        self.assertEqual(Path(second).name, "report_1.txt")
        self.assertEqual(target.read_text(), "first")
        self.assertEqual(Path(second).read_text(), "second")


if __name__ == "__main__":
    unittest.main()
