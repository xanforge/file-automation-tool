"""Self-contained demo on fictional files in a temporary directory.

Nothing outside the temp folder is touched, and the folder is deleted
afterwards unless ``keep=True``. The demo shows the real code paths:
organize (dry-run then execute), duplicate detection, safe renaming and
report generation. It is a simulation with made-up files, not client data.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from .duplicates import find_duplicates
from .organizer import organize_directory
from .renamer import rename_files
from .reporter import generate_report

_FICTIONAL_FILES = {
    "invoice march.pdf": "Fictional invoice, March.",
    "invoice april.pdf": "Fictional invoice, April.",
    "team photo.jpg": "Fictional image bytes.",
    "sales export.csv": "month,total\nmarch,1200\n",
    "notes.txt": "Fictional meeting notes.",
    "notes copy.txt": "Fictional meeting notes.",  # duplicate of notes.txt
    "backup.zip": "Fictional archive bytes.",
    "inbox/receipt 1.pdf": "Fictional receipt one.",
    "inbox/receipt 2.pdf": "Fictional receipt two.",
}


def _seed(root: Path) -> None:
    for relative, content in _FICTIONAL_FILES.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def run_demo(keep: bool = False) -> str:
    """Run the demo and return its transcript."""
    lines: list[str] = []
    tmp = tempfile.TemporaryDirectory(prefix="file-automation-demo-")
    root = Path(tmp.name)
    try:
        _seed(root)
        lines.append("FILE AUTOMATION TOOL - DEMO (fictional files, temp folder)")
        lines.append("=" * 60)
        lines.append(f"Seeded {len(_FICTIONAL_FILES)} fictional files, incl. one duplicate pair.")
        lines.append("")

        lines.append("1) ORGANIZE - dry-run preview (nothing moves yet)")
        preview = organize_directory(str(root), dry_run=True)
        for result in preview:
            lines.append(f"   {result['file']} -> {result['category']}/ ({result['action']})")
        lines.append("")

        lines.append("2) ORGANIZE - execute")
        moved = organize_directory(str(root), dry_run=False)
        lines.append(f"   Moved {sum(1 for r in moved if r['action'] == 'moved')} files; "
                     "collisions would get _1/_2 suffixes, never overwrites.")
        for category in sorted(p.name for p in root.iterdir() if p.is_dir()):
            names = sorted(p.name for p in (root / category).iterdir() if p.is_file())
            if names:
                lines.append(f"   {category}/: {', '.join(names)}")
        lines.append("")

        lines.append("3) DUPLICATES - SHA-256 content match")
        groups = find_duplicates(str(root))
        if groups:
            for index, group in enumerate(groups, start=1):
                names = ", ".join(str(Path(p).relative_to(root)) for p in group)
                lines.append(f"   Group {index}: {names}")
        else:
            lines.append("   No duplicates found.")
        lines.append("")

        lines.append("4) RENAME - dry-run preview, pattern 'receipt-{n}' in Documents/")
        documents = root / "Documents"
        renames = rename_files(
            documents, "receipt-{n}", extensions=[".pdf"], dry_run=True
        )
        for result in renames:
            lines.append(
                f"   {Path(result['source']).name} -> "
                f"{Path(result['destination']).name} ({result['action']})"
            )
        lines.append("   Dry-run only: add --execute on the CLI to apply.")
        lines.append("")

        lines.append("5) REPORT")
        report = generate_report(str(root), moved, groups)
        lines.extend(f"   {line}" if line else "" for line in report.splitlines())
        lines.append("")
        lines.append("Demo complete. No real files were touched.")
        if keep:
            lines.append(f"Kept demo folder: {root}")
        return "\n".join(lines)
    finally:
        if not keep:
            tmp.cleanup()
