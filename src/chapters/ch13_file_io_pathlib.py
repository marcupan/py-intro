"""
Chapter 13: File I/O & pathlib
==============================
Modern file handling in Python using pathlib, open(), csv, json, tempfile, shutil.

JS -> Python mapping:
  - pathlib.Path  ~  Node.js path module, but object-oriented -- path is an object,
                     not just a string you pass to functions
  - open()        ~  fs.readFileSync / fs.createReadStream, but always use as context
                     manager (with) so the file is closed even on exceptions
  - json module   ~  JSON.parse / JSON.stringify
  - csv module    ~  Papa Parse / fast-csv (no built-in equivalent in JS)
  - tempfile      ~  tmp / tmp-promise npm packages
  - shutil        ~  fs-extra npm package (copy, move, rmdir recursive)
"""

from __future__ import annotations

import csv
import json
import shutil
import string
import tempfile
from pathlib import Path


# ---------------------------------------------------------------------------
# 1. pathlib.Path -- object-oriented path handling
# ---------------------------------------------------------------------------
# JS: const p = path.join(__dirname, 'data', 'file.txt')  (string concatenation)
# Python: p = Path(__file__).parent / 'data' / 'file.txt'  (/ operator on objects)

def demonstrate_path_basics() -> None:
    """Show core Path construction and navigation."""
    # Common starting points
    cwd: Path = Path.cwd()  # current working directory
    home: Path = Path.home()  # user's home directory
    this_file: Path = Path(__file__)  # absolute path to this .py file

    print(f"cwd:       {cwd}")
    print(f"home:      {home}")
    print(f"this file: {this_file}")


# ---------------------------------------------------------------------------
# 2. Path operations -- / operator, attributes
# ---------------------------------------------------------------------------
# The / operator on Path objects builds new paths -- no string concatenation needed.

def demonstrate_path_operations() -> None:
    """Show path composition and attribute access."""
    base: Path = Path("/tmp/demo")
    child: Path = base / "subdir" / "report.csv"

    # Path attributes -- read-only properties
    print(child.parent)  # /tmp/demo/subdir
    print(child.name)  # report.csv
    print(child.stem)  # report        (name without suffix)
    print(child.suffix)  # .csv          (extension including the dot)
    print(child.parts)  # ('/', 'tmp', 'demo', 'subdir', 'report.csv')


# ---------------------------------------------------------------------------
# 3. Checking existence
# ---------------------------------------------------------------------------
def demonstrate_existence_checks(path: Path) -> dict[str, bool]:
    """Return a dict of common existence predicates for a path."""
    return {
        "exists": path.exists(),
        "is_file": path.is_file(),
        "is_dir": path.is_dir(),
        "is_symlink": path.is_symlink(),
    }


# ---------------------------------------------------------------------------
# 4. Listing directories
# ---------------------------------------------------------------------------
# JS: fs.readdirSync(dir) -- returns names; you must join to get full paths
# Python: path.iterdir() -- yields full Path objects directly

def list_directory(directory: Path) -> list[Path]:
    """Return all immediate children of directory (files and subdirs)."""
    # .iterdir() yields Path objects -- not just strings
    return list(directory.iterdir())


def find_python_files(directory: Path) -> list[Path]:
    """Return all .py files directly inside directory (non-recursive)."""
    return list(directory.glob("*.py"))


def find_python_files_recursive(directory: Path) -> list[Path]:
    """Return all .py files anywhere under directory (recursive)."""
    # rglob("*.py") is the recursive equivalent of glob("*.py")
    return list(directory.rglob("*.py"))


# ---------------------------------------------------------------------------
# 5. Reading files -- two styles
# ---------------------------------------------------------------------------
# Style A: path.read_text() -- convenience one-liner for small files
# Style B: open() context manager -- more control (encoding, line-by-line, etc.)
# Prefer open() + context manager for anything beyond trivial reads.

def read_text_convenience(path: Path) -> str:
    """Read entire file as a string using the convenience method."""
    # Equivalent to open(path).read(), but closes the file automatically
    return path.read_text(encoding="utf-8")


def read_text_context_manager(path: Path) -> str:
    """Read entire file using explicit context manager."""
    # 'with' guarantees __exit__ (file.close()) runs even if an exception occurs
    # JS analogy: try { data = fs.readFileSync(path, 'utf8') } finally { fd.close() }
    with open(path, encoding="utf-8") as f:
        return f.read()


# ---------------------------------------------------------------------------
# 6. Writing files
# ---------------------------------------------------------------------------
def write_text_convenience(path: Path, content: str) -> None:
    """Write a string to a file -- creates the file if it does not exist."""
    # Overwrites existing content; use mode='a' with open() to append
    path.write_text(content, encoding="utf-8")


def write_text_context_manager(path: Path, content: str) -> None:
    """Write using explicit context manager (preferred for larger writes)."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def append_to_file(path: Path, line: str) -> None:
    """Append a line to an existing file without overwriting."""
    # Mode 'a' opens for appending -- pointer starts at end of file
    with open(path, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ---------------------------------------------------------------------------
# 7. open() modes reference
# ---------------------------------------------------------------------------
# "r"  -- read text (default)
# "w"  -- write text, truncates existing file
# "a"  -- append text, pointer at end
# "rb" -- read binary (images, compressed data, etc.)
# "wb" -- write binary
# "r+" -- read + write without truncating
# Always pass encoding="utf-8" for text modes -- avoids platform-specific defaults.


# ---------------------------------------------------------------------------
# 8. CSV files -- csv module
# ---------------------------------------------------------------------------
# Python's csv module handles quoting, escaping, and line endings correctly.
# JS equivalent: Papa Parse, fast-csv (no standard library option in Node.js).

def read_csv_as_rows(path: Path) -> list[list[str]]:
    """Read CSV file and return list of rows (each row is a list of strings)."""
    with open(path, newline="", encoding="utf-8") as f:
        # newline="" lets the csv module handle line endings uniformly
        reader = csv.reader(f)
        return list(reader)


def read_csv_as_dicts(path: Path) -> list[dict[str, str]]:
    """Read CSV file with header row and return list of dicts."""
    # DictReader maps each row to {header: value} using the first row as keys
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]


def write_csv(path: Path, rows: list[list[str]], headers: list[str]) -> None:
    """Write rows to a CSV file with the given header."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


# ---------------------------------------------------------------------------
# 9. JSON files -- json module
# ---------------------------------------------------------------------------
# json.load(file)   -- parse from file object   (~= JSON.parse(fs.readFileSync(...)))
# json.dump(obj, f) -- serialize to file object  (~= JSON.stringify + fs.writeFileSync)
# json.loads(str)   -- parse from string         (~= JSON.parse)
# json.dumps(obj)   -- serialize to string       (~= JSON.stringify)

def read_json(path: Path) -> object:
    """Parse JSON from a file and return the Python object."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: object, *, indent: int = 2) -> None:
    """Serialize a Python object to a JSON file."""
    with open(path, "w", encoding="utf-8") as f:
        # indent=2 produces human-readable output, like JSON.stringify(data, null, 2)
        json.dump(data, f, indent=indent, ensure_ascii=False)


def json_roundtrip(data: object) -> object:
    """Serialize to string and back -- useful for testing / deep-copy behavior."""
    serialized: str = json.dumps(data)
    return json.loads(serialized)


# ---------------------------------------------------------------------------
# 10. tempfile -- temporary files and directories
# ---------------------------------------------------------------------------
# Temp files are created in the OS temp directory and cleaned up automatically.
# JS equivalent: the 'tmp' or 'tmp-promise' npm packages.

def demonstrate_tempfile() -> None:
    """Show named temporary file and temporary directory usage."""
    # NamedTemporaryFile: the file exists on disk and has a .name attribute.
    # delete=False keeps it after close; the caller is responsible for cleanup.
    with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt",
            delete=False,
            encoding="utf-8"
    ) as tmp:
        tmp.write("temporary data\n")
        tmp_path = Path(tmp.name)
    print(f"temp file: {tmp_path}")
    tmp_path.unlink()  # manual cleanup when delete=False

    # TemporaryDirectory: entire directory is removed when the context exits
    with tempfile.TemporaryDirectory() as tmp_dir:
        work = Path(tmp_dir) / "workfile.txt"
        work.write_text("scratch", encoding="utf-8")
        print(f"temp dir contents: {list(Path(tmp_dir).iterdir())}")
    # tmp_dir is deleted here automatically


# ---------------------------------------------------------------------------
# 11. shutil -- high-level file operations
# ---------------------------------------------------------------------------
# shutil fills the gap left by pathlib for copy/move/delete-tree operations.
# JS equivalent: fs-extra (copySync, moveSync, removeSync).

def copy_file(src: Path, dst: Path) -> None:
    """Copy a file, preserving metadata (timestamps, permissions)."""
    # copy2 ~= cp -p; plain copy() only copies content + permissions, not timestamps
    shutil.copy2(src, dst)


def move_path(src: Path, dst: Path) -> None:
    """Move a file or directory (rename across file systems if needed)."""
    shutil.move(str(src), dst)  # shutil.move accepts str or Path


def remove_directory_tree(directory: Path) -> None:
    """Delete a directory and all its contents recursively."""
    # Equivalent to rm -rf; no confirmation prompt
    shutil.rmtree(directory)


# ---------------------------------------------------------------------------
# 12. Line-by-line reading -- generator pattern for large files
# ---------------------------------------------------------------------------
# For large files, reading line-by-line avoids loading everything into memory.
# JS equivalent: readline interface or async iteration over fs.createReadStream.

def count_lines(path: Path) -> int:
    """Count lines in a file without loading the whole file into memory."""
    count = 0
    # Iterating over a file object yields one line at a time (including '\n')
    with open(path, encoding="utf-8") as f:
        for _ in f:
            count += 1
    return count


def lines_generator(path: Path):  # type: ignore[return]
    """Yield stripped lines from a file one at a time (generator pattern)."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            # strip() removes leading/trailing whitespace including newline chars
            yield line.strip()


# ---------------------------------------------------------------------------
# Exercise 1
# ---------------------------------------------------------------------------
def exercise_1_word_freq_from_file(file_path: Path) -> dict[str, int]:
    """
    Read a text file and return a word frequency dictionary.

    Rules:
    - Case-insensitive: 'Hello' and 'hello' count as the same word.
    - Strip punctuation: 'word,' and 'word' count as the same word.
    - Split tokens on whitespace.

    Args:
        file_path: Path to a plain-text file.

    Returns:
        dict mapping each unique word to its occurrence count.

    Example:
        # File contains: "Hello world hello"
        # Returns:       {'hello': 2, 'world': 1}
    """

    text = file_path.read_text(encoding="utf-8")

    words = text.lower().split()

    freq: dict[str, int] = {}

    for word in words:
        clean_word = word.strip(string.punctuation)

        if clean_word:
            freq[clean_word] = freq.get(clean_word, 0) + 1

    return freq


# ---------------------------------------------------------------------------
# Exercise 2
# ---------------------------------------------------------------------------
def exercise_2_json_merge(paths: list[Path]) -> dict[str, object]:
    """
    Read multiple JSON files (each containing a JSON object / dict) and merge
    them into a single dict.

    Rules:
    - Files are processed left-to-right.
    - Later files override keys from earlier files (shallow merge).
    - Non-dict JSON values in a file are skipped.

    Args:
        paths: List of paths to JSON files.

    Returns:
        Merged dict with combined keys from all files.

    Example:
        # file_a.json: {"a": 1, "b": 2}
        # file_b.json: {"b": 99, "c": 3}
        # Returns:     {'a': 1, 'b': 99, 'c': 3}
    """

    merged_data: dict[str, object] = {}

    for path in paths:
        raw_content = path.read_text(encoding="utf-8")
        data = json.loads(raw_content)

        if isinstance(data, dict):
            merged_data.update(data)

    return merged_data


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    demonstrate_path_basics()
    demonstrate_path_operations()

    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "demo.txt"
        write_text_convenience(p, "Hello, pathlib!\n")
        print(read_text_convenience(p))
        print(demonstrate_existence_checks(p))
