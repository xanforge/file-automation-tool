from pathlib import Path

import pytest

from src.file_automation.organizer import (
    get_category,
    get_unique_destination,
    organize_directory,
)


def test_get_category():
    assert get_category(Path("photo.jpg")) == "Images"
    assert get_category(Path("report.pdf")) == "Documents"
    assert get_category(Path("data.csv")) == "Data"
    assert get_category(Path("song.mp3")) == "Audio"
    assert get_category(Path("video.mp4")) == "Videos"
    assert get_category(Path("archive.zip")) == "Archives"
    assert get_category(Path("unknown.xyz")) == "Other"


def test_missing_directory():
    with pytest.raises(FileNotFoundError):
        organize_directory("does_not_exist")


def test_file_instead_of_directory(tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("test")

    with pytest.raises(NotADirectoryError):
        organize_directory(str(file_path))


def test_dry_run_does_not_move_files(tmp_path):
    file_path = tmp_path / "photo.jpg"
    file_path.write_text("image")

    results = organize_directory(str(tmp_path), dry_run=True)

    assert file_path.exists()
    assert results[0]["action"] == "would_move"


def test_execute_moves_file(tmp_path):
    file_path = tmp_path / "photo.jpg"
    file_path.write_text("image")

    organize_directory(str(tmp_path), dry_run=False)

    assert not file_path.exists()
    assert (tmp_path / "Images" / "photo.jpg").exists()


def test_recursive_organization(tmp_path):
    nested = tmp_path / "nested"
    nested.mkdir()

    file_path = nested / "report.pdf"
    file_path.write_text("report")

    organize_directory(str(tmp_path), dry_run=False)

    assert (tmp_path / "Documents" / "report.pdf").exists()
    assert not file_path.exists()


def test_unique_destination(tmp_path):
    destination = tmp_path / "Documents" / "report.txt"
    destination.parent.mkdir()

    destination.write_text("existing")

    unique = get_unique_destination(destination)

    assert unique.name == "report_1.txt"


def test_collision_does_not_overwrite(tmp_path):
    first = tmp_path / "report.txt"
    second_dir = tmp_path / "nested"
    second_dir.mkdir()
    second = second_dir / "report.txt"

    first.write_text("first")
    second.write_text("second")

    organize_directory(str(tmp_path), dry_run=False)

    first_result = tmp_path / "Documents" / "report.txt"
    second_result = tmp_path / "Documents" / "report_1.txt"

    assert first_result.read_text() == "first"
    assert second_result.read_text() == "second"
