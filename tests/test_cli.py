import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

try:
    import _bootstrap  # noqa: F401
except ImportError:  # pytest imports tests as a package
    from tests import _bootstrap  # noqa: F401
from file_automation.cli import main


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_organize_dry_run_default(self):
        (self.root / "photo.jpg").write_text("img")
        code, out, _ = run_cli(["organize", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("would_move", out)
        self.assertTrue((self.root / "photo.jpg").exists())

    def test_rename_dry_run_then_execute(self):
        (self.root / "scan.pdf").write_text("pdf")
        code, out, _ = run_cli(["rename", str(self.root), "--pattern", "invoice-{n}"])
        self.assertEqual(code, 0)
        self.assertIn("would_rename", out)
        self.assertTrue((self.root / "scan.pdf").exists())

        code, out, _ = run_cli(
            ["rename", str(self.root), "--pattern", "invoice-{n}", "--execute"]
        )
        self.assertEqual(code, 0)
        self.assertTrue((self.root / "invoice-001.pdf").exists())

    def test_rename_without_operation_is_error(self):
        (self.root / "scan.pdf").write_text("pdf")
        code, _, err = run_cli(["rename", str(self.root)])
        self.assertEqual(code, 2)
        self.assertIn("Error:", err)

    def test_duplicates_and_report(self):
        (self.root / "a.txt").write_text("same")
        (self.root / "b.txt").write_text("same")
        code, out, _ = run_cli(["duplicates", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("Duplicate group 1", out)

        code, out, _ = run_cli(["report", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("FILE AUTOMATION REPORT", out)

    def test_missing_directory_returns_2(self):
        code, _, err = run_cli(["organize", str(self.root / "nope")])
        self.assertEqual(code, 2)
        self.assertIn("Error:", err)

    def test_demo_runs_on_fictional_files(self):
        code, out, _ = run_cli(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("DEMO", out)
        self.assertIn("fictional", out.lower())
        self.assertIn("No real files were touched", out)


if __name__ == "__main__":
    unittest.main()
