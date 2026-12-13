from pathlib import Path
import shutil


# Extensions people actually receive, not just the textbook ones: WhatsApp
# voice notes (.opus), iPhone photos (.heic), PowerPoint decks (.pptx),
# old-phone video (.3gp) and modern tarballs (.tar.xz -> suffix .xz) used to
# land in Other/ even though their category is obvious.
FILE_CATEGORIES = {
    "Images": {
        ".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg",
        ".heic", ".heif", ".avif", ".tif", ".tiff",
    },
    "Documents": {
        ".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt",
        ".ppt", ".pptx", ".odp", ".md", ".epub",
    },
    "Spreadsheets": {
        ".xls", ".xlsx", ".ods",
    },
    "Data": {
        ".csv", ".tsv", ".json", ".xml", ".yaml", ".yml", ".log",
    },
    "Audio": {
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a",
        ".opus", ".wma",
    },
    "Videos": {
        ".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv",
        ".3gp", ".m4v",
    },
    "Archives": {
        ".zip", ".rar", ".7z", ".tar", ".gz",
        ".bz2", ".xz", ".zst", ".tgz",
    },
}


def get_category(file_path: Path) -> str:
    """Return the category for a file based on its extension."""
    extension = file_path.suffix.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category

    return "Other"


def get_unique_destination(
    destination: Path, reserved: set[Path] | None = None
) -> Path:
    """Return a destination that neither exists nor is already reserved.

    ``reserved`` tracks destinations planned earlier in the same run, so a
    dry-run preview of two same-named files plans ``report.txt`` and
    ``report_1.txt`` instead of promising the same path twice.
    """
    reserved = reserved or set()
    if not destination.exists() and destination not in reserved:
        return destination

    counter = 1

    while True:
        candidate = (
            destination.parent
            / f"{destination.stem}_{counter}{destination.suffix}"
        )

        if not candidate.exists() and candidate not in reserved:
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
    reserved: set[Path] = set()

    category_names = set(FILE_CATEGORIES) | {"Other"}

    # Shallower files first, then alphabetical: deterministic collision naming.
    ordered = sorted(
        source.rglob("*"),
        key=lambda p: (len(p.relative_to(source).parts), str(p).lower()),
    )
    for file_path in ordered:
        if not file_path.is_file() or file_path.is_symlink():
            continue

        relative_parts = file_path.relative_to(source).parts

        if relative_parts and relative_parts[0] in category_names:
            continue

        category = get_category(file_path)

        destination_dir = source / category
        original_destination = destination_dir / file_path.name
        destination = get_unique_destination(original_destination, reserved)
        reserved.add(destination)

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
