"""Tests for Chapter 06: Modules & Packages."""

import importlib

import pytest

from chapters.ch06_modules_packages import (
    Point,
    dynamic_import,
    exercise_1_module_info,
    exercise_2_lazy_import,
    greet,
    module_exists,
    show_module_search_path,
    stdlib_showcase,
)


# ---------------------------------------------------------------------------
# greet — basic importable function
# ---------------------------------------------------------------------------

class TestGreet:
    def test_greeting_message(self) -> None:
        assert greet("World") == "Hello, World!"

    def test_greeting_with_name(self) -> None:
        result = greet("Python")
        assert "Python" in result


# ---------------------------------------------------------------------------
# module_exists — importlib.util.find_spec
# ---------------------------------------------------------------------------

class TestModuleExists:
    def test_json_exists(self) -> None:
        assert module_exists("json") is True

    def test_os_exists(self) -> None:
        assert module_exists("os") is True

    def test_nonexistent_module(self) -> None:
        assert module_exists("definitely_not_a_real_module_xyz") is False


# ---------------------------------------------------------------------------
# dynamic_import
# ---------------------------------------------------------------------------

class TestDynamicImport:
    def test_imports_json_module(self) -> None:
        mod = dynamic_import("json")
        assert hasattr(mod, "dumps")
        assert hasattr(mod, "loads")

    def test_imported_module_is_functional(self) -> None:
        mod = dynamic_import("json")
        result = mod.dumps({"key": "value"})  # type: ignore[attr-defined]
        assert '"key"' in result


# ---------------------------------------------------------------------------
# show_module_search_path
# ---------------------------------------------------------------------------

class TestModuleSearchPath:
    def test_returns_list(self) -> None:
        path = show_module_search_path()
        assert isinstance(path, list)

    def test_not_empty(self) -> None:
        assert len(show_module_search_path()) > 0


# ---------------------------------------------------------------------------
# stdlib_showcase
# ---------------------------------------------------------------------------

class TestStdlibShowcase:
    def setup_method(self) -> None:
        self.data = stdlib_showcase()

    def test_pathlib_stem(self) -> None:
        assert self.data["pathlib_stem"] == "file"

    def test_pathlib_suffix(self) -> None:
        assert self.data["pathlib_suffix"] == ".txt"

    def test_counter_most_common(self) -> None:
        most_common = self.data["counter_most_common"]
        assert isinstance(most_common, list)
        assert len(most_common) == 2
        # 'a' appears 5 times in 'abracadabra'
        assert most_common[0][0] == "a"

    def test_defaultdict(self) -> None:
        assert self.data["defaultdict_key"] == [1, 2]

    def test_deque_appendleft(self) -> None:
        result = self.data["deque_after_appendleft"]
        assert result[0] == 0   # 0 was appended to the left
        assert len(result) == 3  # maxlen=3 enforced


# ---------------------------------------------------------------------------
# __slots__ via Point class
# ---------------------------------------------------------------------------

class TestPointSlots:
    def test_point_creation(self) -> None:
        p = Point(3.0, 4.0)
        assert p.x == 3.0
        assert p.y == 4.0

    def test_distance_to_origin(self) -> None:
        p = Point(3.0, 4.0)
        assert p.distance_to_origin() == 5.0

    def test_slots_prevents_new_attributes(self) -> None:
        p = Point(1.0, 2.0)
        with pytest.raises(AttributeError):
            p.z = 0.0  # type: ignore[attr-defined]

    def test_no_dict_attribute(self) -> None:
        p = Point(1.0, 2.0)
        assert not hasattr(p, "__dict__")

    def test_repr(self) -> None:
        p = Point(1.5, 2.5)
        r = repr(p)
        assert "1.5" in r
        assert "2.5" in r


# ---------------------------------------------------------------------------
# __all__ behavior
# ---------------------------------------------------------------------------

class TestAll:
    def test_all_is_defined(self) -> None:
        import chapters.ch06_modules_packages as mod
        assert hasattr(mod, "__all__")

    def test_all_contains_public_names(self) -> None:
        import chapters.ch06_modules_packages as mod
        assert "greet" in mod.__all__
        assert "exercise_1_module_info" in mod.__all__
        assert "exercise_2_lazy_import" in mod.__all__


# ---------------------------------------------------------------------------
# Exercise 1: module_info
# ---------------------------------------------------------------------------

class TestExercise1ModuleInfo:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            exercise_1_module_info("json")

    @pytest.mark.skip(reason="implement exercise first")
    def test_returns_dict_with_expected_keys(self) -> None:
        result = exercise_1_module_info("json")
        assert "name" in result
        assert "file" in result
        assert "doc" in result

    @pytest.mark.skip(reason="implement exercise first")
    def test_name_is_correct(self) -> None:
        result = exercise_1_module_info("json")
        assert result["name"] == "json"

    @pytest.mark.skip(reason="implement exercise first")
    def test_file_contains_json(self) -> None:
        result = exercise_1_module_info("json")
        file_val = result["file"]
        assert file_val is not None
        assert "json" in str(file_val).lower()

    @pytest.mark.skip(reason="implement exercise first")
    def test_doc_is_string(self) -> None:
        result = exercise_1_module_info("json")
        assert isinstance(result["doc"], str)

    @pytest.mark.skip(reason="implement exercise first")
    def test_doc_is_first_line_only(self) -> None:
        result = exercise_1_module_info("json")
        doc = result["doc"]
        assert isinstance(doc, str)
        assert "\n" not in doc   # only first line


# ---------------------------------------------------------------------------
# Exercise 2: lazy_import
# ---------------------------------------------------------------------------

class TestExercise2LazyImport:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            exercise_2_lazy_import("json")

    @pytest.mark.skip(reason="implement exercise first")
    def test_returns_module(self) -> None:
        mod = exercise_2_lazy_import("json")
        assert hasattr(mod, "dumps")

    @pytest.mark.skip(reason="implement exercise first")
    def test_same_object_returned_twice(self) -> None:
        # Must return the same object (cached) on repeated calls
        mod1 = exercise_2_lazy_import("os")
        mod2 = exercise_2_lazy_import("os")
        assert mod1 is mod2

    @pytest.mark.skip(reason="implement exercise first")
    def test_module_is_functional(self) -> None:
        mod = exercise_2_lazy_import("json")
        result = mod.dumps({"x": 1})  # type: ignore[attr-defined]
        assert '"x"' in result
