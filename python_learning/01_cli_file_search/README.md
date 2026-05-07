# Project 01: CLI File Search

A grep-like command-line tool built with Python's `pathlib` and `argparse`.

## What You'll Build

A CLI tool that searches for text patterns inside files — similar to `grep`. It supports:

- Searching a single file or an entire directory tree
- Case-sensitive and case-insensitive matching
- Configurable file glob patterns (default: `*.py`)
- Formatted output with file paths and line numbers

## Concepts Covered

| Concept | Python API |
|---|---|
| File I/O | `Path.read_text()`, iterate lines |
| Path manipulation | `pathlib.Path`, `.rglob()`, `.glob()` |
| CLI argument parsing | `argparse.ArgumentParser` |
| Error handling | `try/except UnicodeDecodeError` |
| Type hints | `list[tuple[int, str]]`, `dict[Path, ...]` |

## Setup

```bash
uv sync
```

## Usage

Search a directory for a pattern:

```bash
uv run search "def hello" ./src
```

Search a single file, case-insensitive:

```bash
uv run search -i "hello" ./src/cli_file_search/searcher.py
```

Search only `.txt` files:

```bash
uv run search --glob "*.txt" "TODO" ./docs
```

## What to Implement

Open `src/cli_file_search/searcher.py` and implement the three `# TODO` functions:

1. **`search_in_file`** — reads a file line by line, returns `(line_number, line_content)` tuples for matching lines. Handle `UnicodeDecodeError` for binary files.
2. **`search_in_directory`** — walks a directory using `rglob`/`glob`, calls `search_in_file` for each matching file, returns a dict of results.
3. **`format_results`** — formats the results dict into a human-readable string.

The CLI (`cli.py`) is already complete — you only need to implement the core logic.

## Running Tests

```bash
uv run pytest
uv run pytest -v   # verbose output
```

All tests will fail initially (`NotImplementedError`). Implement the functions one by one until all tests pass.

## Key Takeaways

- `pathlib.Path` is the modern way to handle filesystem paths in Python — prefer it over `os.path`
- Reading files line by line is memory-efficient for large files
- `argparse` handles `--flags`, positional args, defaults, and help text automatically
- Always handle `UnicodeDecodeError` when reading arbitrary files — binary files will raise it
