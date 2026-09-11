from pathlib import Path
import hashlib


def calculate_file_hash(file_path: Path, chunk_size: int = 8192) -> str:
    """Calculate a SHA-256 hash for a file."""
    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        while chunk := file.read(chunk_size):
            sha256.update(chunk)

    return sha256.hexdigest()


def find_duplicates(directory: str) -> list[list[str]]:
    """
    Find duplicate files based on their SHA-256 content hash.

    Returns groups containing file paths with identical contents.
    """
    source = Path(directory).expanduser().resolve()

    if not source.exists():
        raise FileNotFoundError(f"Directory does not exist: {source}")

    if not source.is_dir():
        raise NotADirectoryError(f"Not a directory: {source}")

    hashes: dict[str, list[str]] = {}

    for file_path in source.rglob("*"):
        if not file_path.is_file():
            continue

        file_hash = calculate_file_hash(file_path)
        hashes.setdefault(file_hash, []).append(str(file_path))

    return [
        files
        for files in hashes.values()
        if len(files) > 1
    ]
