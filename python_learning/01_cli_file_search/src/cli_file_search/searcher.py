"""
Core search logic for cli-file-search tool.

This module provides file searching functionality similar to grep.
"""

from pathlib import Path


def search_in_file(
        file_path: Path,
        pattern: str,
        case_sensitive: bool = True,
) -> list[tuple[int, str]]:
    """Search for pattern in a single file.

    Args:
        file_path: Path to the file to search
        pattern: String pattern to find (not regex)
        case_sensitive: Whether search is case-sensitive

    Returns:
        List of (line_number, line_content) for matching lines.
        Line numbers are 1-indexed.
    """

    results = []

    try:
        text = file_path.read_text(encoding="utf-8")

        for line_idx, line in enumerate(text.split("\n"), 1):
            if case_sensitive:
                if pattern in line:
                    results.append((line_idx, line))
            else:
                if pattern.lower() in line.lower():
                    results.append((line_idx, line))

    except UnicodeDecodeError:
        return []

    return results


def search_in_directory(
        directory: Path,
        pattern: str,
        file_glob: str = "*.py",
        case_sensitive: bool = True,
        recursive: bool = True,
) -> dict[Path, list[tuple[int, str]]]:
    """Search pattern in all matching files in directory.

    Returns dict mapping file_path -> list of (line_num, line_content).
    Only include files that have at least one match.

    Args:
        directory: Root directory to search in
        pattern: String pattern to find
        file_glob: Glob pattern for files to include (e.g. "*.py", "*.txt")
        case_sensitive: Whether search is case-sensitive
        recursive: If True use rglob (all subdirectories), else glob (top level only)
    """

    results = {}

    for file_path in directory.rglob(file_glob) if recursive else directory.glob(file_glob):
        file_result = search_in_file(file_path, pattern, case_sensitive)

        if len(file_result) > 0:
            results[file_path] = file_result

    return results


def format_results(
        results: dict[Path, list[tuple[int, str]]],
        show_line_numbers: bool = True,
) -> str:
    """Format search results for human-readable display.

    Output format:
        path/to/file.py:
          42: matching line content
          87: another matching line

    When show_line_numbers is False, omit the "42: " prefix:
        path/to/file.py:
          matching line content

    Args:
        results: Dict mapping file path to list of (line_number, line_content)
        show_line_numbers: Whether to include line numbers in output

    Returns:
        Formatted string (trailing newline optional)
    """

    output = []

    for (file_path, matches) in results.items():
        output.append(f"{file_path}:")

        for line_num, line in matches:
            if show_line_numbers:
                output.append(f"  {line_num}: {line}\n")
            else:
                output.append(f"  {line}\n")

    return "\n".join(output)
