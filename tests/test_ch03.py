"""
Tests for Chapter 03: Data Structures.

Covers:
- list, tuple, dict, set operations
- collections module (Counter, defaultdict, deque)
- slicing
- exercise_1_word_count
- exercise_2_unique_sorted
"""

import pytest
from collections import Counter, defaultdict, deque

from chapters.ch03_data_structures import (
    exercise_1_word_count,
    exercise_2_unique_sorted,
)


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------

class TestList:
    """Verify list mutation and search operations."""

    def test_append(self) -> None:
        lst: list[int] = [1, 2]
        lst.append(3)
        assert lst == [1, 2, 3]

    def test_insert(self) -> None:
        lst = ["a", "c"]
        lst.insert(1, "b")
        assert lst == ["a", "b", "c"]

    def test_extend(self) -> None:
        lst = [1, 2]
        lst.extend([3, 4])
        assert lst == [1, 2, 3, 4]

    def test_pop_last(self) -> None:
        lst = [1, 2, 3]
        assert lst.pop() == 3
        assert lst == [1, 2]

    def test_pop_at_index(self) -> None:
        lst = [1, 2, 3]
        assert lst.pop(0) == 1
        assert lst == [2, 3]

    def test_remove_by_value(self) -> None:
        lst = [1, 2, 3, 2]
        lst.remove(2)
        assert lst == [1, 3, 2]   # removes FIRST occurrence

    def test_sort_in_place(self) -> None:
        lst = [3, 1, 4, 1, 5]
        lst.sort()
        assert lst == [1, 1, 3, 4, 5]

    def test_sorted_returns_new(self) -> None:
        original = [3, 1, 2]
        result = sorted(original)
        assert result == [1, 2, 3]
        assert original == [3, 1, 2]   # not mutated

    def test_sorted_with_key(self) -> None:
        words = ["banana", "fig", "apple"]
        assert sorted(words, key=len) == ["fig", "apple", "banana"]

    def test_in_operator(self) -> None:
        lst = [1, 2, 3]
        assert 2 in lst
        assert 99 not in lst

    def test_reference_semantics(self) -> None:
        a = [1, 2]
        b = a
        b.append(3)
        assert a == [1, 2, 3]

    def test_copy_independence(self) -> None:
        a = [1, 2]
        b = a.copy()
        b.append(3)
        assert a == [1, 2]


# ---------------------------------------------------------------------------
# tuple
# ---------------------------------------------------------------------------

class TestTuple:
    """Tuples are immutable and hashable."""

    def test_immutable(self) -> None:
        t = (1, 2, 3)
        with pytest.raises(TypeError):
            t[0] = 99  # type: ignore[index]

    def test_usable_as_dict_key(self) -> None:
        cache: dict[tuple[int, int], str] = {}
        cache[(0, 0)] = "origin"
        assert cache[(0, 0)] == "origin"

    def test_unpacking(self) -> None:
        x, y = (3.0, 4.0)
        assert x == 3.0
        assert y == 4.0

    def test_single_element_requires_trailing_comma(self) -> None:
        not_a_tuple = (42)      # int, not tuple
        is_a_tuple = (42,)
        assert isinstance(not_a_tuple, int)
        assert isinstance(is_a_tuple, tuple)


# ---------------------------------------------------------------------------
# dict
# ---------------------------------------------------------------------------

class TestDict:
    """Dict operations and safe access."""

    def test_get_with_default(self) -> None:
        d = {"a": 1}
        assert d.get("a", 0) == 1
        assert d.get("missing", 0) == 0

    def test_get_returns_none_for_missing(self) -> None:
        d: dict[str, int] = {}
        assert d.get("key") is None

    def test_missing_key_raises_key_error(self) -> None:
        d: dict[str, int] = {}
        with pytest.raises(KeyError):
            _ = d["missing"]

    def test_setdefault(self) -> None:
        d: dict[str, int] = {}
        d.setdefault("count", 0)
        assert d["count"] == 0
        d.setdefault("count", 99)   # does not overwrite
        assert d["count"] == 0

    def test_items_iteration(self) -> None:
        d = {"a": 1, "b": 2}
        pairs = list(d.items())
        assert ("a", 1) in pairs
        assert ("b", 2) in pairs

    def test_merge_pipe_operator(self) -> None:
        d1 = {"a": 1, "b": 2}
        d2 = {"b": 99, "c": 3}
        merged = d1 | d2
        assert merged == {"a": 1, "b": 99, "c": 3}
        assert d1 == {"a": 1, "b": 2}   # original not mutated

    def test_merge_spread(self) -> None:
        d1 = {"x": 1}
        d2 = {"y": 2}
        merged = {**d1, **d2}
        assert merged == {"x": 1, "y": 2}

    def test_dict_comprehension(self) -> None:
        squared = {n: n ** 2 for n in range(1, 4)}
        assert squared == {1: 1, 2: 4, 3: 9}

    def test_non_string_keys(self) -> None:
        # Python dicts accept any hashable key
        d: dict[int, str] = {1: "one", 2: "two"}
        assert d[1] == "one"


# ---------------------------------------------------------------------------
# set
# ---------------------------------------------------------------------------

class TestSet:
    """Set operations and membership testing."""

    def test_union(self) -> None:
        assert {1, 2} | {2, 3} == {1, 2, 3}

    def test_intersection(self) -> None:
        assert {1, 2, 3} & {2, 3, 4} == {2, 3}

    def test_difference(self) -> None:
        assert {1, 2, 3} - {2, 3} == {1}

    def test_symmetric_difference(self) -> None:
        assert {1, 2, 3} ^ {2, 3, 4} == {1, 4}

    def test_membership_o1(self) -> None:
        large_set = set(range(10000))
        assert 9999 in large_set
        assert 10000 not in large_set

    def test_deduplication(self) -> None:
        dupes = [1, 2, 2, 3, 3, 3]
        assert set(dupes) == {1, 2, 3}


# ---------------------------------------------------------------------------
# collections module
# ---------------------------------------------------------------------------

class TestCounter:
    """Counter — frequency dict with handy extras."""

    def test_counts_characters(self) -> None:
        c = Counter("hello")
        assert c["l"] == 2
        assert c["h"] == 1

    def test_missing_key_returns_zero(self) -> None:
        c: Counter[str] = Counter()
        assert c["absent"] == 0

    def test_most_common(self) -> None:
        c = Counter("aabbbc")
        top = c.most_common(1)
        assert top[0][0] == "b"
        assert top[0][1] == 3

    def test_counter_from_list(self) -> None:
        c = Counter(["a", "b", "a"])
        assert c["a"] == 2


class TestDefaultDict:
    """defaultdict avoids KeyError for missing keys."""

    def test_default_factory_list(self) -> None:
        d: defaultdict[str, list[int]] = defaultdict(list)
        d["key"].append(1)   # no KeyError
        assert d["key"] == [1]

    def test_default_factory_int(self) -> None:
        d: defaultdict[str, int] = defaultdict(int)
        d["counter"] += 1
        assert d["counter"] == 1

    def test_grouping_pattern(self) -> None:
        words = ["apple", "avocado", "banana"]
        groups: defaultdict[str, list[str]] = defaultdict(list)
        for w in words:
            groups[w[0]].append(w)
        assert sorted(groups["a"]) == ["apple", "avocado"]
        assert groups["b"] == ["banana"]


class TestDeque:
    """deque — O(1) appends and pops on both ends."""

    def test_append_and_popleft(self) -> None:
        q: deque[int] = deque()
        q.append(1)
        q.append(2)
        assert q.popleft() == 1   # FIFO order

    def test_appendleft(self) -> None:
        q: deque[str] = deque(["b", "c"])
        q.appendleft("a")
        assert list(q) == ["a", "b", "c"]

    def test_maxlen_rolling_window(self) -> None:
        window: deque[int] = deque(maxlen=3)
        for i in range(5):
            window.append(i)
        assert list(window) == [2, 3, 4]   # oldest evicted


# ---------------------------------------------------------------------------
# Slicing
# ---------------------------------------------------------------------------

class TestSlicing:
    """Python slicing: start:stop:step."""

    def test_basic_slice(self) -> None:
        data = list(range(10))
        assert data[2:5] == [2, 3, 4]

    def test_slice_from_start(self) -> None:
        data = list(range(10))
        assert data[:3] == [0, 1, 2]

    def test_slice_to_end(self) -> None:
        data = list(range(10))
        assert data[7:] == [7, 8, 9]

    def test_negative_index(self) -> None:
        data = list(range(10))
        assert data[-3:] == [7, 8, 9]

    def test_step(self) -> None:
        data = list(range(10))
        assert data[::2] == [0, 2, 4, 6, 8]

    def test_reverse_with_step(self) -> None:
        data = [1, 2, 3, 4, 5]
        assert data[::-1] == [5, 4, 3, 2, 1]

    def test_slice_does_not_mutate(self) -> None:
        original = [1, 2, 3, 4, 5]
        _ = original[::-1]
        assert original == [1, 2, 3, 4, 5]


# ---------------------------------------------------------------------------
# Exercise 1: word_count
# ---------------------------------------------------------------------------

class TestExercise1WordCount:
    """exercise_1_word_count must count word occurrences."""

    def test_basic(self) -> None:
        result = exercise_1_word_count("the cat sat on the mat")
        assert result["the"] == 2
        assert result["cat"] == 1
        assert result["mat"] == 1

    def test_empty_string(self) -> None:
        assert exercise_1_word_count("") == {}

    def test_single_word(self) -> None:
        result = exercise_1_word_count("hello")
        assert result == {"hello": 1}

    def test_case_insensitive(self) -> None:
        result = exercise_1_word_count("Hello hello HELLO")
        assert result.get("hello", result.get("Hello", result.get("HELLO", 0))) == 3

    def test_all_unique(self) -> None:
        result = exercise_1_word_count("a b c d")
        assert len(result) == 4
        for count in result.values():
            assert count == 1

    def test_returns_dict(self) -> None:
        assert isinstance(exercise_1_word_count("test"), dict)

    def test_values_are_ints(self) -> None:
        result = exercise_1_word_count("x y x")
        for v in result.values():
            assert isinstance(v, int)


# ---------------------------------------------------------------------------
# Exercise 2: unique_sorted
# ---------------------------------------------------------------------------

class TestExercise2UniqueSorted:
    """exercise_2_unique_sorted must return sorted unique integers."""

    def test_basic(self) -> None:
        assert exercise_2_unique_sorted([3, 1, 4, 1, 5, 9, 2, 6, 5]) == [1, 2, 3, 4, 5, 6, 9]

    def test_empty(self) -> None:
        assert exercise_2_unique_sorted([]) == []

    def test_all_same(self) -> None:
        assert exercise_2_unique_sorted([1, 1, 1]) == [1]

    def test_already_sorted_unique(self) -> None:
        assert exercise_2_unique_sorted([1, 2, 3]) == [1, 2, 3]

    def test_negative_numbers(self) -> None:
        assert exercise_2_unique_sorted([-3, -1, -2, -1]) == [-3, -2, -1]

    def test_returns_list(self) -> None:
        assert isinstance(exercise_2_unique_sorted([1]), list)

    def test_is_sorted(self) -> None:
        result = exercise_2_unique_sorted([5, 3, 8, 1, 3, 5])
        assert result == sorted(result)

    def test_no_duplicates(self) -> None:
        result = exercise_2_unique_sorted([1, 2, 2, 3, 3, 3])
        assert len(result) == len(set(result))
