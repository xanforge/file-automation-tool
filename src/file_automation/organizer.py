from pathlib import Path
import shutil


FILE_CATEGORIES = {
    "Images": {
        ".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"
    },
    "Documents": {
        ".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt"
    },
    "Spreadsheets": {
        ".xls", ".xlsx", ".ods"
    },
    "Data": {
        ".csv", ".json", ".xml", ".yaml", ".yml"
    },
    "Audio": {
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"
    },
    "Videos": {
        ".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv"
    },
    "Archives": {
        ".zip", ".rar", ".7z", ".tar", ".gz"
    },
}


def get_category(file_path: Path) -> str:
    """Return the category for a file based on its extension."""
    extension = file_path.suffix.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category

    return "Other"


def get_unique_destination(destination: Path) -> Path:
    """Return a destination path that does not already exist."""
    if not destination.exists():
        return destination

    counter = 1

    while True:
        candidate = (
            destination.parent
            / f"{destination.stem}_{counter}{destination.suffix}"
        )

        if not candidate.exists():
            return candidate

        counter += 1


def organize_directory(directory: str, dry_run: bool = True) -> list[dict]:
    """
    Recursively organize files into category folders.

    Existing files are never overwritten. If a filename collision occurs,
    a unique filename is generated automatically.
    """
    source = Path(directory).expanduser().resolve()

    if not source.exists():
        raise FileNotFoundError(f"Directory does not exist: {source}")

    if not source.is_dir():
        raise NotADirectoryError(f"Not a directory: {source}")

    results = []

    category_names = set(FILE_CATEGORIES) | {"Other"}

    for file_path in source.rglob("*"):
        if not file_path.is_file():
            continue

        relative_parts = file_path.relative_to(source).parts

        if relative_parts and relative_parts[0] in category_names:
            continue

        category = get_category(file_path)

        destination_dir = source / category
        original_destination = destination_dir / file_path.name
        destination = get_unique_destination(original_destination)

        renamed = destination.name != file_path.name

        result = {
            "file": str(file_path.relative_to(source)),
            "category": category,
            "destination": str(destination),
            "action": "would_move" if dry_run else "moved",
            "renamed": renamed,
        }

        if renamed:
            result["original_destination"] = str(original_destination)

        if not dry_run:
            destination_dir.mkdir(exist_ok=True)
            shutil.move(str(file_path), str(destination))

        results.append(result)

    return results
