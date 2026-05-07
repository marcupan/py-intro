"""Tests for cli_file_search.searcher module.

These tests are COMPLETE — implement the functions in searcher.py to make them pass.
"""
from pathlib import Path

from cli_file_search.searcher import format_results, search_in_directory, search_in_file


# ---------------------------------------------------------------------------
# search_in_file
# ---------------------------------------------------------------------------


def test_search_in_file_finds_pattern(tmp_path: Path) -> None:
    """Basic case: pattern present in file returns non-empty list."""
    f = tmp_path / "sample.py"
    f.write_text("def greet():\n    print('hello')\n")

    results = search_in_file(f, "hello")

    assert len(results) == 1
    assert results[0][1] == "    print('hello')"


def test_search_in_file_no_match(tmp_path: Path) -> None:
    """Pattern not in file returns empty list."""
    f = tmp_path / "sample.py"
    f.write_text("def greet():\n    print('hello')\n")

    results = search_in_file(f, "goodbye")

    assert results == []


def test_search_in_file_case_sensitive(tmp_path: Path) -> None:
    """Case-sensitive search: 'Hello' should NOT match line containing only 'hello'."""
    f = tmp_path / "sample.py"
    f.write_text("hello world\n")

    results = search_in_file(f, "Hello", case_sensitive=True)

    assert results == []


def test_search_in_file_case_insensitive(tmp_path: Path) -> None:
    """Case-insensitive search: 'Hello' matches 'hello'."""
    f = tmp_path / "sample.py"
    f.write_text("hello world\n")

    results = search_in_file(f, "Hello", case_sensitive=False)

    assert len(results) == 1
    assert "hello world" in results[0][1]


def test_search_in_file_line_numbers(tmp_path: Path) -> None:
    """Line numbers are 1-indexed and correct."""
    f = tmp_path / "sample.py"
    f.write_text("line one\nline two\nline three\n")

    results = search_in_file(f, "two")

    assert len(results) == 1
    line_num, content = results[0]
    assert line_num == 2
    assert content == "line two"


def test_search_in_file_multiple_matches(tmp_path: Path) -> None:
    """Multiple matching lines are all returned in order."""
    f = tmp_path / "sample.py"
    f.write_text("foo bar\nbaz\nfoo baz\nquux\n")

    results = search_in_file(f, "foo")

    assert len(results) == 2
    assert results[0][0] == 1  # first match on line 1
    assert results[1][0] == 3  # second match on line 3


def test_search_in_file_binary_file_does_not_crash(tmp_path: Path) -> None:
    """Binary files (UnicodeDecodeError) return empty list without raising."""
    binary = tmp_path / "data.bin"
    binary.write_bytes(b"\x00\xFF\xFE\x80\x90")

    # Should not raise; binary files are skipped
    results = search_in_file(binary, "anything")

    assert results == []


# ---------------------------------------------------------------------------
# search_in_directory
# ---------------------------------------------------------------------------


def test_search_in_directory_finds_in_multiple_files(sample_dir: Path) -> None:
    """Pattern found in multiple files returns all of them."""
    results = search_in_directory(sample_dir, "hello", recursive=True)

    # "hello" appears in main.py, utils.py, and subdir/nested.py
    assert len(results) >= 2


def test_search_in_directory_only_matching_files(sample_dir: Path) -> None:
    """Files with no match are excluded from results."""
    # "add" only appears in utils.py
    results = search_in_directory(sample_dir, "def add", recursive=True)

    assert len(results) == 1
    matched_names = [p.name for p in results]
    assert "utils.py" in matched_names


def test_search_in_directory_recursive(sample_dir: Path) -> None:
    """Recursive search finds matches in subdirectories."""
    results = search_in_directory(sample_dir, "HelloClass", recursive=True)

    matched_names = [p.name for p in results]
    assert "nested.py" in matched_names


def test_search_in_directory_non_recursive(sample_dir: Path) -> None:
    """Non-recursive search does NOT descend into subdirectories."""
    # HelloClass is only in subdir/nested.py
    results = search_in_directory(sample_dir, "HelloClass", recursive=False)

    assert len(results) == 0


def test_search_in_directory_glob_filter(sample_dir: Path) -> None:
    """file_glob restricts which files are searched."""
    # Create a .txt file that contains the pattern
    (sample_dir / "notes.txt").write_text("hello from text file\n")

    # Search only .txt files
    py_results = search_in_directory(sample_dir, "hello", file_glob="*.py", recursive=False)
    txt_results = search_in_directory(sample_dir, "hello", file_glob="*.txt", recursive=False)

    txt_names = [p.name for p in txt_results]
    assert "notes.txt" in txt_names

    py_names = [p.name for p in py_results]
    assert "notes.txt" not in py_names


# ---------------------------------------------------------------------------
# format_results
# ---------------------------------------------------------------------------


def test_format_results_with_line_numbers(tmp_path: Path) -> None:
    """format_results includes file path header and 'line_num: content' lines."""
    file_path = tmp_path / "example.py"
    results = {file_path: [(3, "    return True"), (7, "    return False")]}

    output = format_results(results, show_line_numbers=True)

    assert str(file_path) in output
    assert "3:" in output
    assert "return True" in output
    assert "7:" in output
    assert "return False" in output


def test_format_results_without_line_numbers(tmp_path: Path) -> None:
    """format_results without line numbers omits the number prefix."""
    file_path = tmp_path / "example.py"
    results = {file_path: [(3, "    return True")]}

    output = format_results(results, show_line_numbers=False)

    assert "return True" in output
    # The line number "3:" should NOT appear (but the file path header may have ":")
    lines = output.splitlines()
    content_lines = [ln for ln in lines if "return True" in ln]
    assert len(content_lines) == 1
    assert not content_lines[0].strip().startswith("3:")


def test_format_results_empty(tmp_path: Path) -> None:
    """format_results with an empty dict returns an empty or whitespace-only string."""
    output = format_results({}, show_line_numbers=True)
    assert output.strip() == ""
