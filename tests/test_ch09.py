"""
Tests for Chapter 09: Type Hints & Pydantic
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from chapters.ch09_type_hints_pydantic import (
    Config,
    QueryBuilder,
    SignupForm,
    User,
    build_url,
    exercise_2_first_or_default,
    find_user,
    greet,
    identity,
    make_request,
    normalize_id,
)


# ---------------------------------------------------------------------------
# Basic type hint functions
# ---------------------------------------------------------------------------

def test_greet_returns_greeting() -> None:
    assert greet("Alice") == "Hello, Alice!"


def test_greet_repeated() -> None:
    result = greet("Bob", 2)
    assert "Hello, Bob!" in result


def test_find_user_found() -> None:
    assert find_user(1) == "Alice"
    assert find_user(2) == "Bob"


def test_find_user_not_found_returns_none() -> None:
    assert find_user(99) is None


def test_normalize_id_int() -> None:
    assert normalize_id(42) == "42"


def test_normalize_id_str() -> None:
    assert normalize_id("abc") == "abc"


# ---------------------------------------------------------------------------
# TypedDict
# ---------------------------------------------------------------------------

def test_typed_dict_works_as_dict() -> None:
    config: Config = {"url": "localhost", "port": 8080}
    assert config["url"] == "localhost"
    assert config["port"] == 8080


def test_build_url_from_typed_dict() -> None:
    config: Config = {"url": "api.example.com", "port": 443}
    result = build_url(config)
    assert result == "http://api.example.com:443"


def test_typed_dict_is_plain_dict_at_runtime() -> None:
    """TypedDict produces a regular dict — no special class at runtime."""
    config: Config = {"url": "x", "port": 1}
    assert isinstance(config, dict)


# ---------------------------------------------------------------------------
# TypeVar / generics
# ---------------------------------------------------------------------------

def test_identity_int() -> None:
    assert identity(42) == 42


def test_identity_str() -> None:
    assert identity("hello") == "hello"


def test_identity_list() -> None:
    lst = [1, 2, 3]
    assert identity(lst) is lst


# ---------------------------------------------------------------------------
# Literal
# ---------------------------------------------------------------------------

def test_make_request_default_method() -> None:
    result = make_request("/api")
    assert result == "GET /api"


def test_make_request_post() -> None:
    result = make_request("/api/users", "post")
    assert result == "POST /api/users"


# ---------------------------------------------------------------------------
# QueryBuilder (Self type)
# ---------------------------------------------------------------------------

def test_query_builder_chaining() -> None:
    query = QueryBuilder().where("age > 18").limit(5).build()
    assert "age > 18" in query
    assert "LIMIT 5" in query


def test_query_builder_multiple_where() -> None:
    query = QueryBuilder().where("a=1").where("b=2").build()
    assert "a=1 AND b=2" in query


def test_query_builder_copy_is_independent() -> None:
    original = QueryBuilder().where("x=1")
    copy = original.copy()
    copy.where("y=2")
    assert original.build() != copy.build()


# ---------------------------------------------------------------------------
# Pydantic BaseModel — valid and invalid
# ---------------------------------------------------------------------------

def test_pydantic_user_valid() -> None:
    user = User(id=1, name="Alice", email="a@b.com", age=25)
    assert user.name == "Alice"
    assert user.age == 25
    assert user.address is None


def test_pydantic_user_invalid_missing_field() -> None:
    """Missing required fields must raise ValidationError."""
    with pytest.raises(ValidationError):
        User(id=1, name="Alice")  # type: ignore[call-arg]


def test_pydantic_user_coerces_int_string() -> None:
    """Pydantic coerces "30" -> 30 for int fields by default."""
    user = User(id="1", name="Bob", email="b@c.com", age="30")  # type: ignore[arg-type]
    assert user.age == 30
    assert user.id == 1


def test_pydantic_model_dump() -> None:
    user = User(id=1, name="Alice", email="a@b.com", age=25)
    data = user.model_dump()
    assert isinstance(data, dict)
    assert data["name"] == "Alice"


def test_pydantic_model_validate_from_dict() -> None:
    data = {"id": 2, "name": "Bob", "email": "bob@example.com", "age": 22}
    user = User.model_validate(data)
    assert user.id == 2


# ---------------------------------------------------------------------------
# Pydantic validators
# ---------------------------------------------------------------------------

def test_signup_form_valid() -> None:
    form = SignupForm(
        username="alice",
        email="alice@example.com",
        password="secret",
        confirm_password="secret",
    )
    assert form.username == "alice"


def test_signup_form_uppercase_username_raises() -> None:
    with pytest.raises(ValidationError) as exc_info:
        SignupForm(
            username="Alice",
            email="alice@example.com",
            password="secret",
            confirm_password="secret",
        )
    errors = exc_info.value.errors()
    assert any("lowercase" in str(e["msg"]) for e in errors)


def test_signup_form_invalid_email_raises() -> None:
    with pytest.raises(ValidationError):
        SignupForm(
            username="alice",
            email="not-an-email",
            password="secret",
            confirm_password="secret",
        )


def test_signup_form_password_mismatch_raises() -> None:
    with pytest.raises(ValidationError) as exc_info:
        SignupForm(
            username="alice",
            email="alice@example.com",
            password="secret1",
            confirm_password="secret2",
        )
    errors = exc_info.value.errors()
    assert any("match" in str(e["msg"]) for e in errors)


# ---------------------------------------------------------------------------
# Exercise 2: first_or_default
# ---------------------------------------------------------------------------

def test_first_or_default_non_empty_list() -> None:
    with pytest.raises(NotImplementedError):
        exercise_2_first_or_default([1, 2, 3], 0)


def test_exercise_2_placeholder_raises() -> None:
    """Exercise must raise NotImplementedError until implemented."""
    with pytest.raises(NotImplementedError):
        exercise_2_first_or_default([], 99)


# ---------------------------------------------------------------------------
# Exercise 1: Product model — tested via the class directly
# ---------------------------------------------------------------------------

def test_product_exercise_placeholder_raises() -> None:
    """
    The Product model in its placeholder form should raise NotImplementedError
    when price_with_tax is accessed.
    Once the exercise is implemented, update these tests.
    """
    from chapters.ch09_type_hints_pydantic import Product
    product = Product(name="Widget", price=10.0, category="electronics")  # type: ignore[call-arg]
    with pytest.raises(NotImplementedError):
        _ = product.price_with_tax
