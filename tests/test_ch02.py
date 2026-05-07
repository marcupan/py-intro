"""
Tests for Chapter 02: Functions and Control Flow.

Covers:
- match statement behaviour
- walrus operator
- for/else pattern
- exercise_1_fizzbuzz
- exercise_2_flatten
"""

import pytest

from chapters.ch02_functions_control import (
    classify_http_status,
    classify_value,
    describe_shape,
    exercise_1_fizzbuzz,
    exercise_2_flatten,
    find_long_words,
    find_prime_factor,
    label_sign,
    parse_number,
    repeat,
    search_item,
    total,
)


# ---------------------------------------------------------------------------
# Function definitions and parameter types
# ---------------------------------------------------------------------------

class TestFunctionFeatures:
    """Verify function signatures work as documented."""

    def test_total_variadic(self) -> None:
        assert total(1, 2, 3, 4) == 10
        assert total() == 0
        assert total(5) == 5

    def test_repeat_keyword_only(self) -> None:
        assert repeat("hi", 3, separator="-") == "hi-hi-hi"
        assert repeat("x", 2) == "xx"
        assert repeat("a") == "a"

    def test_repeat_keyword_only_enforced(self) -> None:
        # separator is keyword-only — cannot pass as positional
        with pytest.raises(TypeError):
            repeat("hi", 3, "-")  # type: ignore[call-arg]

    def test_parse_number_int(self) -> None:
        assert parse_number("42") == 42
        assert isinstance(parse_number("42"), int)

    def test_parse_number_float(self) -> None:
        result = parse_number("3.14")
        assert result == pytest.approx(3.14)
        assert isinstance(result, float)

    def test_parse_number_invalid(self) -> None:
        assert parse_number("abc") is None


# ---------------------------------------------------------------------------
# match statement
# ---------------------------------------------------------------------------

class TestMatchStatement:
    """Verify structural pattern matching behaviour."""

    def test_exact_match_200(self) -> None:
        assert classify_http_status(200) == "OK"

    def test_exact_match_201(self) -> None:
        assert classify_http_status(201) == "Created"

    def test_or_pattern_301(self) -> None:
        assert classify_http_status(301) == "Redirect"

    def test_or_pattern_302(self) -> None:
        assert classify_http_status(302) == "Redirect"

    def test_guard_client_error(self) -> None:
        assert classify_http_status(404).startswith("Client error")
        assert "404" in classify_http_status(404)

    def test_guard_server_error(self) -> None:
        assert classify_http_status(500).startswith("Server error")

    def test_wildcard_default(self) -> None:
        assert classify_http_status(999) == "Unknown"

    def test_describe_circle(self) -> None:
        result = describe_shape({"type": "circle", "radius": 5})
        assert "circle" in result.lower()
        assert "5" in result

    def test_describe_rectangle(self) -> None:
        result = describe_shape({"type": "rectangle", "width": 4, "height": 6})
        assert "4" in result and "6" in result

    def test_describe_unknown_shape(self) -> None:
        result = describe_shape({"type": "pentagon"})
        assert "pentagon" in result.lower()

    def test_classify_negative_int(self) -> None:
        assert classify_value(-3) == "negative int: -3"

    def test_classify_positive_int(self) -> None:
        assert classify_value(42) == "positive int: 42"

    def test_classify_empty_string(self) -> None:
        assert classify_value("") == "empty string"

    def test_classify_non_empty_string(self) -> None:
        result = classify_value("hello")
        assert "string" in result
        assert "5" in result   # length of "hello"

    def test_classify_empty_list(self) -> None:
        assert classify_value([]) == "empty list"

    def test_classify_non_empty_list(self) -> None:
        result = classify_value([1, 2, 3])
        assert "list" in result
        assert "1" in result   # first element

    def test_classify_none(self) -> None:
        assert classify_value(None) == "None"


# ---------------------------------------------------------------------------
# Walrus operator
# ---------------------------------------------------------------------------

class TestWalrusOperator:
    """Walrus := assigns and returns value in one expression."""

    def test_find_long_words(self) -> None:
        words = ["cat", "elephant", "dog", "python", "go"]
        result = find_long_words(words, min_length=4)
        assert "elephant" in result
        assert "python" in result
        assert "cat" not in result
        assert "go" not in result

    def test_find_long_words_empty(self) -> None:
        assert find_long_words([], min_length=3) == []

    def test_find_long_words_none_qualify(self) -> None:
        assert find_long_words(["a", "bb", "ccc"], min_length=5) == []


# ---------------------------------------------------------------------------
# Ternary expression
# ---------------------------------------------------------------------------

class TestTernary:
    """Verify ternary (conditional expression) behaviour."""

    def test_label_positive(self) -> None:
        assert label_sign(5) == "positive"

    def test_label_negative(self) -> None:
        assert label_sign(-1) == "negative"

    def test_label_zero(self) -> None:
        assert label_sign(0) == "zero"


# ---------------------------------------------------------------------------
# for/else pattern
# ---------------------------------------------------------------------------

class TestForElse:
    """for/else: else runs only when loop completes without break."""

    def test_prime_factor_found(self) -> None:
        assert find_prime_factor(49) == 7
        assert find_prime_factor(100) == 2

    def test_prime_factor_none_for_prime(self) -> None:
        assert find_prime_factor(17) is None
        assert find_prime_factor(2) is None
        assert find_prime_factor(97) is None

    def test_search_item_found(self) -> None:
        result = search_item(["a", "b", "c"], "b")
        assert "Found" in result

    def test_search_item_not_found(self) -> None:
        result = search_item(["a", "b", "c"], "z")
        assert "not found" in result


# ---------------------------------------------------------------------------
# Exercise 1: FizzBuzz with match
# ---------------------------------------------------------------------------

class TestExercise1FizzBuzz:
    """exercise_1_fizzbuzz must use match and return correct list."""

    def test_length(self) -> None:
        assert len(exercise_1_fizzbuzz(15)) == 15

    def test_value_1(self) -> None:
        result = exercise_1_fizzbuzz(15)
        assert result[0] == "1"

    def test_value_3_is_fizz(self) -> None:
        result = exercise_1_fizzbuzz(15)
        assert result[2] == "Fizz"

    def test_value_5_is_buzz(self) -> None:
        result = exercise_1_fizzbuzz(15)
        assert result[4] == "Buzz"

    def test_value_15_is_fizzbuzz(self) -> None:
        result = exercise_1_fizzbuzz(15)
        assert result[14] == "FizzBuzz"

    def test_value_16_is_number_string(self) -> None:
        result = exercise_1_fizzbuzz(16)
        assert result[15] == "16"

    def test_first_five(self) -> None:
        assert exercise_1_fizzbuzz(5) == ["1", "2", "Fizz", "4", "Buzz"]

    def test_single_element(self) -> None:
        assert exercise_1_fizzbuzz(1) == ["1"]

    def test_all_elements_are_strings(self) -> None:
        for item in exercise_1_fizzbuzz(20):
            assert isinstance(item, str)


# ---------------------------------------------------------------------------
# Exercise 2: flatten
# ---------------------------------------------------------------------------

class TestExercise2Flatten:
    """exercise_2_flatten must flatten one level of nesting."""

    def test_basic_flatten(self) -> None:
        assert exercise_2_flatten([[1, 2], [3, 4]]) == [1, 2, 3, 4]

    def test_empty_outer(self) -> None:
        assert exercise_2_flatten([]) == []

    def test_empty_inner(self) -> None:
        assert exercise_2_flatten([[], []]) == []

    def test_mixed_empty_and_non_empty(self) -> None:
        assert exercise_2_flatten([[1], [], [2, 3]]) == [1, 2, 3]

    def test_single_element_lists(self) -> None:
        assert exercise_2_flatten([[1], [2], [3]]) == [1, 2, 3]

    def test_preserves_order(self) -> None:
        assert exercise_2_flatten([[3, 1], [4, 1], [5]]) == [3, 1, 4, 1, 5]

    def test_returns_list(self) -> None:
        assert isinstance(exercise_2_flatten([[1]]), list)
