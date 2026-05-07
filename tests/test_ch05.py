"""Tests for Chapter 05: Error Handling."""

import contextlib
import warnings

import pytest

from chapters.ch05_error_handling import (
    AppError,
    DatabaseError,
    NotFoundError,
    ValidationError,
    demonstrate_exception_group,
    demonstrate_try_else_finally,
    exercise_1_safe_divide,
    exercise_2_parse_config,
    fetch_user,
    process_positive,
    safe_delete,
    safe_parse,
    show_hierarchy,
)


# ---------------------------------------------------------------------------
# try / except / else / finally behavior
# ---------------------------------------------------------------------------

class TestTryElseFinally:
    def test_contains_parsed_value(self) -> None:
        result = demonstrate_try_else_finally()
        assert "parsed: 42" in result

    def test_else_runs_on_success(self) -> None:
        result = demonstrate_try_else_finally()
        assert "else: no exception occurred" in result

    def test_finally_always_runs(self) -> None:
        result = demonstrate_try_else_finally()
        assert "finally: always executes" in result


# ---------------------------------------------------------------------------
# Exception hierarchy
# ---------------------------------------------------------------------------

class TestExceptionHierarchy:
    def test_file_not_found_caught_by_os_error(self) -> None:
        result = show_hierarchy()
        assert result["FileNotFoundError caught by OSError"] is True

    def test_value_error_caught_by_exception(self) -> None:
        result = show_hierarchy()
        assert result["ValueError caught by Exception"] is True


# ---------------------------------------------------------------------------
# safe_parse — multiple except clauses
# ---------------------------------------------------------------------------

class TestSafeParse:
    def test_valid_integer_string(self) -> None:
        assert safe_parse("99") == 99

    def test_invalid_string_returns_zero(self) -> None:
        assert safe_parse("abc") == 0

    def test_none_raises_type_error(self) -> None:
        with pytest.raises(TypeError):
            safe_parse(None)


# ---------------------------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------------------------

class TestCustomExceptions:
    def test_app_error_is_value_error(self) -> None:
        # AppError inherits from ValueError — can be caught as ValueError
        with pytest.raises(ValueError):
            raise AppError("something went wrong", code=400)

    def test_app_error_has_code(self) -> None:
        err = AppError("bad request", code=400)
        assert err.code == 400
        assert err.message == "bad request"

    def test_app_error_str(self) -> None:
        err = AppError("forbidden", code=403)
        assert "[403]" in str(err)
        assert "forbidden" in str(err)

    def test_not_found_error_code(self) -> None:
        err = NotFoundError("User")
        assert err.code == 404
        assert "User" in str(err)

    def test_not_found_is_app_error(self) -> None:
        with pytest.raises(AppError):
            raise NotFoundError("Article")

    def test_validation_error_has_field(self) -> None:
        err = ValidationError("email", "must be a valid email address")
        assert err.field == "email"
        assert err.code == 422


# ---------------------------------------------------------------------------
# Chained exceptions — raise ... from ...
# ---------------------------------------------------------------------------

class TestChainedExceptions:
    def test_database_error_raised(self) -> None:
        with pytest.raises(DatabaseError):
            fetch_user(-1)

    def test_original_cause_preserved(self) -> None:
        with pytest.raises(DatabaseError) as exc_info:
            fetch_user(-1)
        # __cause__ is set by raise ... from ...
        assert exc_info.value.__cause__ is not None
        assert isinstance(exc_info.value.__cause__, ValueError)

    def test_valid_user_id_returns_dict(self) -> None:
        user = fetch_user(1)
        assert user["id"] == 1


# ---------------------------------------------------------------------------
# process_positive — assert behavior
# ---------------------------------------------------------------------------

class TestAssert:
    def test_positive_number_doubles(self) -> None:
        assert process_positive(5) == 10

    def test_non_positive_raises_assertion_error(self) -> None:
        with pytest.raises(AssertionError):
            process_positive(-1)

    def test_zero_raises_assertion_error(self) -> None:
        with pytest.raises(AssertionError):
            process_positive(0)


# ---------------------------------------------------------------------------
# contextlib.suppress
# ---------------------------------------------------------------------------

class TestSuppress:
    def test_missing_key_does_not_raise(self) -> None:
        d: dict[str, object] = {"a": 1}
        safe_delete(d, "nonexistent")   # must not raise
        assert "a" in d

    def test_existing_key_is_deleted(self) -> None:
        d: dict[str, object] = {"a": 1, "b": 2}
        safe_delete(d, "a")
        assert "a" not in d


# ---------------------------------------------------------------------------
# Exception groups (Python 3.11+)
# ---------------------------------------------------------------------------

class TestExceptionGroups:
    def test_returns_list(self) -> None:
        result = demonstrate_exception_group()
        assert isinstance(result, list)
        assert len(result) > 0

    def test_value_error_caught(self) -> None:
        result = demonstrate_exception_group()
        assert any("ValueError" in item for item in result)

    def test_type_error_caught(self) -> None:
        result = demonstrate_exception_group()
        assert any("TypeError" in item for item in result)

    def test_key_error_caught(self) -> None:
        result = demonstrate_exception_group()
        assert any("KeyError" in item for item in result)


# ---------------------------------------------------------------------------
# Exercise 1: safe_divide
# ---------------------------------------------------------------------------

class TestExercise1SafeDivide:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            exercise_1_safe_divide(10.0, 2.0)

    @pytest.mark.skip(reason="implement exercise first")
    def test_normal_division(self) -> None:
        assert exercise_1_safe_divide(10.0, 2.0) == 5.0

    @pytest.mark.skip(reason="implement exercise first")
    def test_division_by_zero_returns_none(self) -> None:
        assert exercise_1_safe_divide(5.0, 0.0) is None

    @pytest.mark.skip(reason="implement exercise first")
    def test_negative_numbers(self) -> None:
        result = exercise_1_safe_divide(-6.0, 2.0)
        assert result == -3.0

    @pytest.mark.skip(reason="implement exercise first")
    def test_float_result(self) -> None:
        result = exercise_1_safe_divide(1.0, 3.0)
        assert result is not None
        assert abs(result - 0.3333) < 0.001


# ---------------------------------------------------------------------------
# Exercise 2: parse_config
# ---------------------------------------------------------------------------

class TestExercise2ParseConfig:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            exercise_2_parse_config({"port": "8080"})

    @pytest.mark.skip(reason="implement exercise first")
    def test_valid_data(self) -> None:
        result = exercise_2_parse_config({"port": "8080", "timeout": "30"})
        assert result == {"port": 8080, "timeout": 30}

    @pytest.mark.skip(reason="implement exercise first")
    def test_empty_dict(self) -> None:
        assert exercise_2_parse_config({}) == {}

    @pytest.mark.skip(reason="implement exercise first")
    def test_invalid_value_raises_value_error(self) -> None:
        with pytest.raises(ValueError) as exc_info:
            exercise_2_parse_config({"port": "abc"})
        assert "port" in str(exc_info.value)

    @pytest.mark.skip(reason="implement exercise first")
    def test_error_message_contains_field_name(self) -> None:
        with pytest.raises(ValueError, match="timeout"):
            exercise_2_parse_config({"port": "8080", "timeout": "not_a_number"})
