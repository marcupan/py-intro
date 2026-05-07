"""Tests for Chapter 13: File I/O & pathlib."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from chapters.ch13_file_io_pathlib import (
    append_to_file,
    count_lines,
    demonstrate_existence_checks,
    find_python_files,
    find_python_files_recursive,
    list_directory,
    lines_generator,
    read_csv_as_dicts,
    read_csv_as_rows,
    read_json,
    read_text_context_manager,
    read_text_convenience,
    write_csv,
    write_json,
    write_text_context_manager,
    write_text_convenience,
    exercise_1_word_freq_from_file,
    exercise_2_json_merge,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_text_file(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def make_json_file(tmp_path: Path, name: str, data: object) -> Path:
    p = tmp_path / name
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# Path operations
# ---------------------------------------------------------------------------

class TestPathOperations:
    def test_existence_checks_file(self, tmp_path: Path) -> None:
        f = tmp_path / "file.txt"
        f.write_text("hi", encoding="utf-8")
        result = demonstrate_existence_checks(f)
        assert result["exists"] is True
        assert result["is_file"] is True
        assert result["is_dir"] is False

    def test_existence_checks_dir(self, tmp_path: Path) -> None:
        result = demonstrate_existence_checks(tmp_path)
        assert result["exists"] is True
        assert result["is_dir"] is True
        assert result["is_file"] is False

    def test_existence_checks_missing(self, tmp_path: Path) -> None:
        result = demonstrate_existence_checks(tmp_path / "ghost.txt")
        assert result["exists"] is False

    def test_list_directory(self, tmp_path: Path) -> None:
        (tmp_path / "a.txt").write_text("a", encoding="utf-8")
        (tmp_path / "b.txt").write_text("b", encoding="utf-8")
        children = list_directory(tmp_path)
        assert len(children) == 2
        # iterdir() yields full Path objects
        for c in children:
            assert isinstance(c, Path)

    def test_find_python_files(self, tmp_path: Path) -> None:
        (tmp_path / "foo.py").write_text("", encoding="utf-8")
        (tmp_path / "bar.py").write_text("", encoding="utf-8")
        (tmp_path / "readme.txt").write_text("", encoding="utf-8")
        result = find_python_files(tmp_path)
        names = {p.name for p in result}
        assert names == {"foo.py", "bar.py"}

    def test_find_python_files_recursive(self, tmp_path: Path) -> None:
        sub = tmp_path / "sub"
        sub.mkdir()
        (tmp_path / "top.py").write_text("", encoding="utf-8")
        (sub / "nested.py").write_text("", encoding="utf-8")
        result = find_python_files_recursive(tmp_path)
        names = {p.name for p in result}
        assert "top.py" in names
        assert "nested.py" in names


# ---------------------------------------------------------------------------
# Read / write text
# ---------------------------------------------------------------------------

class TestReadWriteText:
    def test_write_and_read_convenience(self, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        write_text_convenience(p, "hello")
        assert read_text_convenience(p) == "hello"

    def test_write_and_read_context_manager(self, tmp_path: Path) -> None:
        p = tmp_path / "test.txt"
        write_text_context_manager(p, "world")
        assert read_text_context_manager(p) == "world"

    def test_append_to_file(self, tmp_path: Path) -> None:
        p = tmp_path / "log.txt"
        write_text_convenience(p, "")
        append_to_file(p, "line1")
        append_to_file(p, "line2")
        content = read_text_convenience(p)
        assert "line1\n" in content
        assert "line2\n" in content

    def test_count_lines(self, tmp_path: Path) -> None:
        p = make_text_file(tmp_path, "lines.txt", "a\nb\nc\n")
        assert count_lines(p) == 3

    def test_lines_generator(self, tmp_path: Path) -> None:
        p = make_text_file(tmp_path, "gen.txt", "first\nsecond\nthird\n")
        result = list(lines_generator(p))
        assert result == ["first", "second", "third"]


# ---------------------------------------------------------------------------
# CSV
# ---------------------------------------------------------------------------

class TestCsv:
    def test_write_and_read_as_rows(self, tmp_path: Path) -> None:
        p = tmp_path / "data.csv"
        write_csv(p, [["Alice", "30"], ["Bob", "25"]], ["name", "age"])
        rows = read_csv_as_rows(p)
        assert rows[0] == ["name", "age"]
        assert rows[1] == ["Alice", "30"]
        assert rows[2] == ["Bob", "25"]

    def test_read_as_dicts(self, tmp_path: Path) -> None:
        p = tmp_path / "data.csv"
        write_csv(p, [["Alice", "30"]], ["name", "age"])
        dicts = read_csv_as_dicts(p)
        assert len(dicts) == 1
        assert dicts[0]["name"] == "Alice"
        assert dicts[0]["age"] == "30"


# ---------------------------------------------------------------------------
# JSON
# ---------------------------------------------------------------------------

class TestJson:
    def test_write_and_read_json(self, tmp_path: Path) -> None:
        p = tmp_path / "config.json"
        data = {"key": "value", "number": 42, "flag": True}
        write_json(p, data)
        loaded = read_json(p)
        assert loaded == data

    def test_json_preserves_unicode(self, tmp_path: Path) -> None:
        p = tmp_path / "unicode.json"
        data = {"greeting": "привіт"}
        write_json(p, data)
        raw = p.read_text(encoding="utf-8")
        # ensure_ascii=False means Cyrillic characters appear as-is
        assert "привіт" in raw


# ---------------------------------------------------------------------------
# Exercise 1: word frequency
# ---------------------------------------------------------------------------

class TestExercise1WordFreq:
    def test_raises_not_implemented(self, tmp_path: Path) -> None:
        p = make_text_file(tmp_path, "t.txt", "hello")
        with pytest.raises(NotImplementedError):
            exercise_1_word_freq_from_file(p)

    @pytest.mark.skip(reason="implement exercise first")
    def test_basic_frequency(self, tmp_path: Path) -> None:
        p = make_text_file(tmp_path, "words.txt", "hello world hello")
        result = exercise_1_word_freq_from_file(p)
        assert result["hello"] == 2
        assert result["world"] == 1

    @pytest.mark.skip(reason="implement exercise first")
    def test_case_insensitive(self, tmp_path: Path) -> None:
        p = make_text_file(tmp_path, "case.txt", "Hello HELLO hello")
        result = exercise_1_word_freq_from_file(p)
        assert result["hello"] == 3

    @pytest.mark.skip(reason="implement exercise first")
    def test_strips_punctuation(self, tmp_path: Path) -> None:
        p = make_text_file(tmp_path, "punct.txt", "word, word. word!")
        result = exercise_1_word_freq_from_file(p)
        assert result["word"] == 3

    @pytest.mark.skip(reason="implement exercise first")
    def test_empty_file(self, tmp_path: Path) -> None:
        p = make_text_file(tmp_path, "empty.txt", "")
        assert exercise_1_word_freq_from_file(p) == {}


# ---------------------------------------------------------------------------
# Exercise 2: JSON merge
# ---------------------------------------------------------------------------

class TestExercise2JsonMerge:
    def test_raises_not_implemented(self, tmp_path: Path) -> None:
        p = make_json_file(tmp_path, "a.json", {"x": 1})
        with pytest.raises(NotImplementedError):
            exercise_2_json_merge([p])

    @pytest.mark.skip(reason="implement exercise first")
    def test_single_file(self, tmp_path: Path) -> None:
        p = make_json_file(tmp_path, "a.json", {"a": 1})
        assert exercise_2_json_merge([p]) == {"a": 1}

    @pytest.mark.skip(reason="implement exercise first")
    def test_later_overrides_earlier(self, tmp_path: Path) -> None:
        a = make_json_file(tmp_path, "a.json", {"a": 1, "b": 2})
        b = make_json_file(tmp_path, "b.json", {"b": 99, "c": 3})
        result = exercise_2_json_merge([a, b])
        assert result == {"a": 1, "b": 99, "c": 3}

    @pytest.mark.skip(reason="implement exercise first")
    def test_empty_list(self, tmp_path: Path) -> None:
        assert exercise_2_json_merge([]) == {}

    @pytest.mark.skip(reason="implement exercise first")
    def test_non_dict_file_skipped(self, tmp_path: Path) -> None:
        a = make_json_file(tmp_path, "a.json", {"a": 1})
        b = make_json_file(tmp_path, "b.json", [1, 2, 3])  # array -- skip
        result = exercise_2_json_merge([a, b])
        assert result == {"a": 1}
