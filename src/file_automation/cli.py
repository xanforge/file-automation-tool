import argparse

from .organizer import organize_directory
from .duplicates import find_duplicates
from .reporter import generate_report


def main():
    parser = argparse.ArgumentParser(
        description="Automate file organization, duplicate detection, and reporting."
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    organize_parser = subparsers.add_parser(
        "organize",
        help="Organize files into category folders.",
    )
    organize_parser.add_argument("directory")
    organize_parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually move files. Without this flag, runs in dry-run mode.",
    )

    duplicate_parser = subparsers.add_parser(
        "duplicates",
        help="Find duplicate files.",
    )
    duplicate_parser.add_argument("directory")

    report_parser = subparsers.add_parser(
        "report",
        help="Generate an automation report.",
    )
    report_parser.add_argument("directory")

    args = parser.parse_args()

    if args.command == "organize":
        results = organize_directory(
            args.directory,
            dry_run=not args.execute,
        )

        for result in results:
            print(
                f"{result['file']} -> "
                f"{result['category']} "
                f"({result['action']})"
            )

    elif args.command == "duplicates":
        groups = find_duplicates(args.directory)

        if not groups:
            print("No duplicate files found.")
            return

        for index, group in enumerate(groups, start=1):
            print(f"\nDuplicate group {index}:")
            for file_path in group:
                print(f"  {file_path}")

    elif args.command == "report":
        results = organize_directory(
            args.directory,
            dry_run=True,
        )
        duplicates = find_duplicates(args.directory)

        print(
            generate_report(
                args.directory,
                results,
                duplicates,
            )
        )


if __name__ == "__main__":
    main()
