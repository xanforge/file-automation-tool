"""Duplicate detection by SHA-256 content hash (read-only)."""

from __future__ import annotations

import hashlib
from pathlib import Path


def calculate_file_hash(file_path: Path, chunk_size: int = 8192) -> str:
    """Calculate a SHA-256 hash for a file."""
    sha256 = hashlib.sha256()
    with file_path.open("rb") as file:
        while chunk := file.read(chunk_size):
            sha256.update(chunk)
    return sha256.hexdigest()


def find_duplicates(directory: str | Path) -> list[list[str]]:
    """Return groups of paths whose file contents are identical.

    Files are grouped by size first, so only same-sized files are hashed.
    Symlinks are skipped. Output order is deterministic (sorted paths).
    Nothing is moved or deleted; deciding what to keep stays with you.
    """
    source = Path(directory).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"Directory does not exist: {source}")
    if not source.is_dir():
        raise NotADirectoryError(f"Not a directory: {source}")

    by_size: dict[int, list[Path]] = {}
    for file_path in sorted(source.rglob("*")):
        if file_path.is_file() and not file_path.is_symlink():
            by_size.setdefault(file_path.stat().st_size, []).append(file_path)

    hashes: dict[str, list[str]] = {}
    for same_size in by_size.values():
        if len(same_size) < 2:
            continue
        for file_path in same_size:
            hashes.setdefault(calculate_file_hash(file_path), []).append(str(file_path))

    groups = [sorted(files) for files in hashes.values() if len(files) > 1]
    return sorted(groups)
