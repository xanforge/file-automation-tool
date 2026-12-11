from pathlib import Path
from datetime import datetime


def generate_report(
    directory: str,
    organization_results: list[dict] | None = None,
    duplicate_groups: list[list[str]] | None = None,
) -> str:
    """Generate a human-readable automation report."""

    source = Path(directory).expanduser().resolve()

    if not source.exists():
        raise FileNotFoundError(f"Directory does not exist: {source}")

    organization_results = organization_results or []
    duplicate_groups = duplicate_groups or []

    moved = sum(
        1 for result in organization_results
        if result.get("action") == "moved"
    )

    skipped = sum(
        1 for result in organization_results
        if result.get("action") == "skipped_existing"
    )

    would_move = sum(
        1 for result in organization_results
        if result.get("action") == "would_move"
    )

    duplicate_files = sum(len(group) for group in duplicate_groups)

    lines = [
        "FILE AUTOMATION REPORT",
        "=" * 50,
        f"Directory: {source}",
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "ORGANIZATION",
        "-" * 50,
        f"Files processed: {len(organization_results)}",
        f"Files moved: {moved}",
        f"Files skipped: {skipped}",
        f"Files identified for moving (dry-run): {would_move}",
        "",
        "DUPLICATES",
        "-" * 50,
        f"Duplicate groups: {len(duplicate_groups)}",
        f"Files involved in duplicates: {duplicate_files}",
        "",
    ]

    if duplicate_groups:
        lines.append("DUPLICATE GROUPS")
        lines.append("-" * 50)

        for index, group in enumerate(duplicate_groups, start=1):
            lines.append(f"Group {index}:")

            for file_path in group:
                lines.append(f"  - {file_path}")

            lines.append("")

    return "\n".join(lines)


def save_report(report: str, output_path: str) -> str:
    """Save a report to a text file without overwriting an existing one.

    If the target exists, ``_1``, ``_2``, ... is appended and the actual
    path written is returned.
    """
    destination = Path(output_path).expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    candidate = destination
    counter = 1
    while candidate.exists():
        candidate = destination.parent / f"{destination.stem}_{counter}{destination.suffix}"
        counter += 1
    candidate.write_text(report, encoding="utf-8")
    return str(candidate)
