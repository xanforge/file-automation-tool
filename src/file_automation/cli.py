"""Command-line interface.

Every mutating command is dry-run by default; pass ``--execute`` to apply.
Existing files are never overwritten.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .demo import run_demo
from .duplicates import find_duplicates
from .organizer import organize_directory
from .renamer import rename_files
from .reporter import generate_report, save_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="file-automation",
        description=(
            "Organize files by type, find duplicates, batch-rename safely, "
            "and generate reports. Dry-run by default; --execute applies."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    organize = subparsers.add_parser("organize", help="Organize files into category folders.")
    organize.add_argument("directory")
    organize.add_argument("--execute", action="store_true",
                          help="Actually move files. Without this flag, dry-run preview only.")

    duplicates = subparsers.add_parser("duplicates", help="Find duplicate files by SHA-256 content.")
    duplicates.add_argument("directory")

    rename = subparsers.add_parser(
        "rename",
        help="Batch-rename files in a directory (dry-run by default, never overwrites).",
    )
    rename.add_argument("directory")
    rename.add_argument(
        "--pattern",
        help="Name pattern with {name}, {n} and {ext}, e.g. 'invoice-{n}' or '{name}_final'.",
    )
    rename.add_argument("--prefix", default="", help="Text added before the name ({n} allowed).")
    rename.add_argument("--suffix", default="", help="Text added after the name ({n} allowed).")
    rename.add_argument("--find", default="", help="Text (or regex with --regex) to replace in names.")
    rename.add_argument("--replace", default="", help="Replacement for --find.")
    rename.add_argument("--regex", action="store_true", help="Treat --find as a regular expression.")
    rename.add_argument("--case", choices=["lower", "upper", "title"],
                        help="Change the case of file names.")
    rename.add_argument("--start", type=int, default=1, help="First sequence number (default 1).")
    rename.add_argument("--padding", type=int, default=3,
                        help="Zero-pad sequence numbers to this width (default 3).")
    rename.add_argument("--recursive", action="store_true", help="Include subdirectories.")
    rename.add_argument("--extensions",
                        help="Comma-separated extensions to include, e.g. '.pdf,.jpg'.")
    rename.add_argument("--execute", action="store_true",
                        help="Actually rename files. Without this flag, dry-run preview only.")

    report = subparsers.add_parser("report", help="Generate an automation report (read-only).")
    report.add_argument("directory")
    report.add_argument("--output", help="Also save the report to this file (never overwrites).")

    demo = subparsers.add_parser(
        "demo", help="Run a self-contained demo on fictional files in a temp folder."
    )
    demo.add_argument("--keep", action="store_true",
                      help="Keep the demo temp folder afterwards and print its path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "organize":
            results = organize_directory(args.directory, dry_run=not args.execute)
            if not results:
                print("No files to organize.")
            for result in results:
                print(f"{result['file']} -> {result['category']} ({result['action']})")
            if results and not args.execute:
                print("\nDry-run only. Re-run with --execute to move files.")

        elif args.command == "duplicates":
            groups = find_duplicates(args.directory)
            if not groups:
                print("No duplicate files found.")
            for index, group in enumerate(groups, start=1):
                print(f"\nDuplicate group {index}:")
                for file_path in group:
                    print(f"  {file_path}")

        elif args.command == "rename":
            extensions = (
                [ext.strip() for ext in args.extensions.split(",") if ext.strip()]
                if args.extensions
                else None
            )
            results = rename_files(
                args.directory,
                args.pattern,
                prefix=args.prefix,
                suffix=args.suffix,
                find=args.find,
                replace=args.replace,
                use_regex=args.regex,
                case=args.case,
                start=args.start,
                padding=args.padding,
                recursive=args.recursive,
                extensions=extensions,
                dry_run=not args.execute,
            )
            if not results:
                print("No matching files to rename.")
            for result in results:
                note = " (collision resolved, no overwrite)" if result["collision_resolved"] else ""
                print(
                    f"{Path(result['source']).name} -> "
                    f"{Path(result['destination']).name} ({result['action']}){note}"
                )
            if results and not args.execute:
                print("\nDry-run only. Re-run with --execute to rename files.")

        elif args.command == "report":
            results = organize_directory(args.directory, dry_run=True)
            duplicates = find_duplicates(args.directory)
            text = generate_report(args.directory, results, duplicates)
            print(text)
            if args.output:
                print(f"Saved report to: {save_report(text, args.output)}")

        elif args.command == "demo":
            print(run_demo(keep=args.keep))
    except (FileNotFoundError, NotADirectoryError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
