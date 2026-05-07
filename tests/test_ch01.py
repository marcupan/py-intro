"""
Tests for Chapter 01: Variables and Types.

Covers:
- Core concept verification (type system behaviour)
- exercise_1_safe_int_parse
- exercise_2_describe_type
"""

import pytest

from chapters.ch01_variables_types import (
    exercise_1_safe_int_parse,
    exercise_2_describe_type,
)


# ---------------------------------------------------------------------------
# Core concept tests — verify documented behaviour works as expected
# ---------------------------------------------------------------------------

class TestDynamicTyping:
    """Python types are dynamic at runtime."""

    def test_variable_changes_type(self) -> None:
        x: object = 42
        assert isinstance(x, int)
        x = "now a string"
        assert isinstance(x, str)

    def test_type_returns_class(self) -> None:
        assert type(42) is int
        assert type("hello") is str
        assert type([]) is list
        assert type(None) is type(None)

    def test_bool_is_subclass_of_int(self) -> None:
        # Python-specific: bool inherits from int
        assert isinstance(True, int)
        assert True + True == 2

    def test_true_false_capitalised(self) -> None:
        assert True is not False
        assert bool(1) is True
        assert bool(0) is False


class TestImmutability:
    """str and tuple are immutable; list and dict are mutable."""

    def test_string_immutable(self) -> None:
        s = "hello"
        with pytest.raises(TypeError):
            s[0] = "H"  # type: ignore[index]

    def test_tuple_immutable(self) -> None:
        t = (1, 2, 3)
        with pytest.raises(TypeError):
            t[0] = 99  # type: ignore[index]

    def test_list_mutable(self) -> None:
        lst = [1, 2, 3]
        lst[0] = 99
        assert lst[0] == 99

    def test_list_reference_sharing(self) -> None:
        # Assigning a list does NOT copy it — both names point to same object
        a = [1, 2, 3]
        b = a
        b.append(4)
        assert a == [1, 2, 3, 4]

    def test_list_copy_independence(self) -> None:
        a = [1, 2, 3]
        b = a.copy()
        b.append(4)
        assert a == [1, 2, 3]


class TestNoneAndOptional:
    """None is the only null-like value; check with 'is', not '=='."""

    def test_none_is_none(self) -> None:
        value: str | None = None
        assert value is None
        assert value is not 0
        assert value is not ""
        assert value is not False

    def test_none_is_falsy(self) -> None:
        assert not None

    def test_optional_str_accepts_none(self) -> None:
        def first_char(s: str | None) -> str | None:
            return s[0] if s else None

        assert first_char("hello") == "h"
        assert first_char(None) is None
        assert first_char("") is None


class TestStrings:
    """f-strings, methods, and string features."""

    def test_fstring_basic(self) -> None:
        name = "World"
        assert f"Hello, {name}!" == "Hello, World!"

    def test_fstring_expression(self) -> None:
        assert f"{2 + 2}" == "4"

    def test_fstring_format_spec(self) -> None:
        assert f"{3.14159:.2f}" == "3.14"

    def test_strip(self) -> None:
        assert "  hello  ".strip() == "hello"

    def test_split_join(self) -> None:
        assert "a,b,c".split(",") == ["a", "b", "c"]
        assert ",".join(["a", "b", "c"]) == "a,b,c"

    def test_in_operator_for_substring(self) -> None:
        assert "llo" in "hello"
        assert "xyz" not in "hello"

    def test_raw_string_no_escape(self) -> None:
        raw = r"\n"
        assert len(raw) == 2   # backslash and n, NOT a newline


class TestNumericTypes:
    """int, float, and their edge cases."""

    def test_int_arbitrary_precision(self) -> None:
        big = 2 ** 100
        assert big > 10 ** 29   # no overflow in Python

    def test_floor_division(self) -> None:
        assert 7 // 2 == 3
        assert -7 // 2 == -4   # floor toward negative infinity

    def test_modulo(self) -> None:
        assert 7 % 2 == 1
        assert 10 % 5 == 0

    def test_exponentiation(self) -> None:
        assert 2 ** 10 == 1024

    def test_int_truncates_toward_zero(self) -> None:
        # int() truncates (does not round)
        assert int(3.9) == 3
        assert int(-3.9) == -3

    def test_float_base_conversion(self) -> None:
        assert int("ff", 16) == 255
        assert int("1010", 2) == 10


class TestMultipleAssignment:
    """Tuple unpacking and starred assignment."""

    def test_basic_swap(self) -> None:
        a, b = 1, 2
        a, b = b, a
        assert a == 2 and b == 1

    def test_starred_first(self) -> None:
        first, *rest = [1, 2, 3, 4, 5]
        assert first == 1
        assert rest == [2, 3, 4, 5]

    def test_starred_last(self) -> None:
        *head, last = [1, 2, 3, 4, 5]
        assert last == 5
        assert head == [1, 2, 3, 4]

    def test_starred_middle(self) -> None:
        first, *middle, last = [1, 2, 3, 4, 5]
        assert first == 1
        assert middle == [2, 3, 4]
        assert last == 5


# ---------------------------------------------------------------------------
# Exercise 1: safe_int_parse
# ---------------------------------------------------------------------------

class TestExercise1SafeIntParse:
    """exercise_1_safe_int_parse must parse strings or return 0 on failure."""

    def test_valid_positive(self) -> None:
        assert exercise_1_safe_int_parse("42") == 42

    def test_valid_negative(self) -> None:
        assert exercise_1_safe_int_parse("-5") == -5

    def test_valid_zero(self) -> None:
        assert exercise_1_safe_int_parse("0") == 0

    def test_invalid_string(self) -> None:
        assert exercise_1_safe_int_parse("abc") == 0

    def test_empty_string(self) -> None:
        assert exercise_1_safe_int_parse("") == 0

    def test_float_string(self) -> None:
        # "3.14" is not a valid int string — should return 0
        assert exercise_1_safe_int_parse("3.14") == 0

    def test_whitespace_string(self) -> None:
        # leading/trailing spaces — int("  42  ") actually works in Python
        # but "  abc  " should return 0
        assert exercise_1_safe_int_parse("  abc  ") == 0

    def test_large_number(self) -> None:
        assert exercise_1_safe_int_parse("1000000") == 1_000_000

    def test_return_type_is_int(self) -> None:
        result = exercise_1_safe_int_parse("5")
        assert isinstance(result, int)


# ---------------------------------------------------------------------------
# Exercise 2: describe_type
# ---------------------------------------------------------------------------

class TestExercise2DescribeType:
    """exercise_2_describe_type must return '<type>: <value>' strings."""

    def test_integer(self) -> None:
        assert exercise_2_describe_type(42) == "int: 42"

    def test_string(self) -> None:
        assert exercise_2_describe_type("hello") == "str: hello"

    def test_list(self) -> None:
        result = exercise_2_describe_type([1, 2, 3])
        assert result.startswith("list:")

    def test_none(self) -> None:
        assert exercise_2_describe_type(None) == "NoneType: None"

    def test_boolean(self) -> None:
        # bool.__name__ is "bool"
        assert exercise_2_describe_type(True) == "bool: True"

    def test_float(self) -> None:
        assert exercise_2_describe_type(3.14) == "float: 3.14"

    def test_dict(self) -> None:
        result = exercise_2_describe_type({"a": 1})
        assert result.startswith("dict:")

    def test_return_type_is_str(self) -> None:
        result = exercise_2_describe_type(0)
        assert isinstance(result, str)

    def test_format_contains_colon_space(self) -> None:
        result = exercise_2_describe_type(99)
        assert ": " in result
