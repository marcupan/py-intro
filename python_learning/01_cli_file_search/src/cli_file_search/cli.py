"""CLI entry point for cli-file-search."""

import argparse
import sys
from pathlib import Path

from cli_file_search.searcher import format_results, search_in_directory, search_in_file


def main() -> None:
    """CLI entry point."""

    parser = argparse.ArgumentParser(
        description="Search for patterns in files (like grep)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("pattern", help="Pattern to search for")
    parser.add_argument("path", type=Path, help="File or directory to search")
    parser.add_argument("-i", "--ignore-case", action="store_true", help="Case-insensitive search")
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        default=True,
        help="Search recursively (default: True)",
    )
    parser.add_argument("--glob", default="*.py", help="File pattern to search (default: *.py)")
    parser.add_argument("-n", "--no-line-numbers", action="store_true", help="Hide line numbers")

    args = parser.parse_args()
    case_sensitive = not args.ignore_case

    if args.path.is_file():
        matches = {args.path: search_in_file(args.path, args.pattern, case_sensitive)}
    else:
        matches = search_in_directory(
            args.path, args.pattern, args.glob, case_sensitive, args.recursive
        )

    if not any(matches.values()):
        print("No matches found.")
        sys.exit(1)

    print(format_results(matches, not args.no_line_numbers))


if __name__ == "__main__":
    main()
