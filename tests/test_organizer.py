import tempfile
import unittest
from pathlib import Path

try:
    import _bootstrap  # noqa: F401  (puts src/ on sys.path)
except ImportError:  # pytest imports tests as a package
    from tests import _bootstrap  # noqa: F401
from file_automation.organizer import (
    get_category,
    get_unique_destination,
    organize_directory,
)


class OrganizerTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_get_category(self):
        self.assertEqual(get_category(Path("photo.jpg")), "Images")
        self.assertEqual(get_category(Path("report.PDF")), "Documents")
        self.assertEqual(get_category(Path("data.csv")), "Data")
        self.assertEqual(get_category(Path("sheet.xlsx")), "Spreadsheets")
        self.assertEqual(get_category(Path("song.mp3")), "Audio")
        self.assertEqual(get_category(Path("video.mp4")), "Videos")
        self.assertEqual(get_category(Path("archive.zip")), "Archives")
        self.assertEqual(get_category(Path("unknown.xyz")), "Other")

    def test_get_category_files_people_actually_send(self):
        # WhatsApp voice note, iPhone photo, PowerPoint deck, old-phone
        # video and a modern tarball: obvious categories, not Other.
        self.assertEqual(get_category(Path("PTT-20261213-WA0001.opus")), "Audio")
        self.assertEqual(get_category(Path("IMG_4021.HEIC")), "Images")
        self.assertEqual(get_category(Path("pitch.pptx")), "Documents")
        self.assertEqual(get_category(Path("clip.3gp")), "Videos")
        self.assertEqual(get_category(Path("backup.tar.xz")), "Archives")
        self.assertEqual(get_category(Path("export.tsv")), "Data")

    def test_organize_whatsapp_voice_note(self):
        voice = self.root / "PTT-20261213-WA0001.opus"
        voice.write_bytes(b"voice")
        organize_directory(str(self.root), dry_run=False)
        self.assertTrue((self.root / "Audio" / voice.name).exists())

    def test_missing_directory(self):
        with self.assertRaises(FileNotFoundError):
            organize_directory(str(self.root / "does_not_exist"))

    def test_file_instead_of_directory(self):
        file_path = self.root / "file.txt"
        file_path.write_text("test")
        with self.assertRaises(NotADirectoryError):
            organize_directory(str(file_path))

    def test_dry_run_does_not_move_files(self):
        file_path = self.root / "photo.jpg"
        file_path.write_text("image")
        results = organize_directory(str(self.root), dry_run=True)
        self.assertTrue(file_path.exists())
        self.assertEqual(results[0]["action"], "would_move")
        self.assertFalse((self.root / "Images").exists())

    def test_execute_moves_file(self):
        file_path = self.root / "photo.jpg"
        file_path.write_text("image")
        organize_directory(str(self.root), dry_run=False)
        self.assertFalse(file_path.exists())
        self.assertTrue((self.root / "Images" / "photo.jpg").exists())

    def test_recursive_organization(self):
        nested = self.root / "nested"
        nested.mkdir()
        file_path = nested / "report.pdf"
        file_path.write_text("report")
        organize_directory(str(self.root), dry_run=False)
        self.assertTrue((self.root / "Documents" / "report.pdf").exists())
        self.assertFalse(file_path.exists())

    def test_unique_destination(self):
        destination = self.root / "Documents" / "report.txt"
        destination.parent.mkdir()
        destination.write_text("existing")
        self.assertEqual(get_unique_destination(destination).name, "report_1.txt")

    def test_collision_does_not_overwrite(self):
        (self.root / "report.txt").write_text("first")
        nested = self.root / "nested"
        nested.mkdir()
        (nested / "report.txt").write_text("second")
        organize_directory(str(self.root), dry_run=False)
        self.assertEqual((self.root / "Documents" / "report.txt").read_text(), "first")
        self.assertEqual((self.root / "Documents" / "report_1.txt").read_text(), "second")

    def test_dry_run_collision_plans_unique_destinations(self):
        (self.root / "report.txt").write_text("first")
        nested = self.root / "nested"
        nested.mkdir()
        (nested / "report.txt").write_text("second")
        results = organize_directory(str(self.root), dry_run=True)
        destinations = [Path(r["destination"]).name for r in results]
        self.assertEqual(sorted(destinations), ["report.txt", "report_1.txt"])


if __name__ == "__main__":
    unittest.main()
