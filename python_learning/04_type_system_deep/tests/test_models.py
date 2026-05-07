"""Tests for type_system.models (Pydantic v2 exercises).

These tests are COMPLETE — implement the models in models.py to make them pass.
"""
from decimal import Decimal

import pytest
from pydantic import ValidationError

from type_system.models import Address, Order, OrderItem, User


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_address(**overrides: object) -> Address:
    defaults = {
        "street": "123 Main St",
        "city": "New York",
        "country": "US",
        "postal_code": "10001",
    }
    return Address(**{**defaults, **overrides})  # type: ignore[arg-type]


def make_user(**overrides: object) -> User:
    defaults = {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "age": 30,
        "address": make_address(),
    }
    return User(**{**defaults, **overrides})  # type: ignore[arg-type]


def make_order(**overrides: object) -> Order:
    defaults = {
        "id": 1,
        "user_id": 42,
        "items": [
            OrderItem(product_id=1, quantity=2, unit_price=Decimal("9.99")),
            OrderItem(product_id=2, quantity=1, unit_price=Decimal("4.99")),
        ],
        "discount_pct": 0.0,
    }
    return Order(**{**defaults, **overrides})  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Address
# ---------------------------------------------------------------------------


def test_address_valid() -> None:
    """Valid address is created without errors."""
    addr = make_address()
    assert addr.street == "123 Main St"
    assert addr.city == "New York"
    assert addr.postal_code == "10001"


def test_address_country_auto_uppercase() -> None:
    """Country string is automatically uppercased regardless of input case."""
    addr_lower = make_address(country="us")
    addr_mixed = make_address(country="Gb")

    assert addr_lower.country == "US"
    assert addr_mixed.country == "GB"


def test_address_country_already_uppercase() -> None:
    """Country that is already uppercase is stored unchanged."""
    addr = make_address(country="DE")
    assert addr.country == "DE"


def test_address_invalid_missing_field() -> None:
    """Missing required field raises ValidationError."""
    with pytest.raises(ValidationError):
        Address(city="NYC", country="US", postal_code="10001")  # missing street


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------


def test_user_valid() -> None:
    """Valid user is created with all fields accessible."""
    user = make_user()
    assert user.id == 1
    assert user.name == "John Doe"
    assert user.email == "john@example.com"
    assert user.age == 30
    assert isinstance(user.address, Address)


def test_user_initials_two_words() -> None:
    """Initials of a two-word name are the two first letters uppercased."""
    user = make_user(name="John Doe")
    assert user.initials == "JD"


def test_user_initials_single_word() -> None:
    """Initials of a single-word name is that word's first letter."""
    user = make_user(name="Alice")
    assert user.initials == "A"


def test_user_initials_lowercase_name() -> None:
    """Initials are always uppercase even when name is lowercase."""
    user = make_user(name="john doe")
    assert user.initials == "JD"


def test_user_invalid_email() -> None:
    """Invalid email raises ValidationError."""
    with pytest.raises(ValidationError):
        make_user(email="not-an-email")


def test_user_invalid_age_negative() -> None:
    """Negative age raises ValidationError."""
    with pytest.raises(ValidationError):
        make_user(age=-1)


def test_user_invalid_age_too_old() -> None:
    """Age above 150 raises ValidationError."""
    with pytest.raises(ValidationError):
        make_user(age=200)


def test_user_invalid_name_too_short() -> None:
    """Name shorter than 2 characters raises ValidationError."""
    with pytest.raises(ValidationError):
        make_user(name="A")


# ---------------------------------------------------------------------------
# OrderItem (sanity check — already implemented)
# ---------------------------------------------------------------------------


def test_order_item_total() -> None:
    """OrderItem.total equals unit_price * quantity."""
    item = OrderItem(product_id=1, quantity=3, unit_price=Decimal("5.00"))
    assert item.total == Decimal("15.00")


# ---------------------------------------------------------------------------
# Order
# ---------------------------------------------------------------------------


def test_order_valid() -> None:
    """Valid order is created and accessible."""
    order = make_order()
    assert order.id == 1
    assert order.user_id == 42
    assert len(order.items) == 2


def test_order_subtotal_computed_correctly() -> None:
    """subtotal is the sum of all item totals."""
    order = make_order()
    # item1: 2 * 9.99 = 19.98, item2: 1 * 4.99 = 4.99 → subtotal = 24.97
    assert order.subtotal == Decimal("24.97")


def test_order_total_no_discount() -> None:
    """total equals subtotal when discount_pct is 0."""
    order = make_order(discount_pct=0.0)
    assert order.total == order.subtotal


def test_order_total_with_discount() -> None:
    """total correctly applies discount percentage."""
    order = make_order(discount_pct=10.0)
    expected = order.subtotal * Decimal("0.9")
    assert order.total == expected


def test_order_duplicate_product_ids_raises() -> None:
    """Order with duplicate product_ids raises ValidationError."""
    with pytest.raises(ValidationError):
        Order(
            id=1,
            user_id=42,
            items=[
                OrderItem(product_id=1, quantity=1, unit_price=Decimal("9.99")),
                OrderItem(product_id=1, quantity=2, unit_price=Decimal("9.99")),  # duplicate!
            ],
        )


def test_order_empty_items_raises() -> None:
    """Order with empty items list raises ValidationError."""
    with pytest.raises(ValidationError):
        Order(id=1, user_id=42, items=[])
