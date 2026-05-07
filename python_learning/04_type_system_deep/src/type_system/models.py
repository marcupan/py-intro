"""Pydantic v2 models for a simple e-commerce domain.

Exercises:
    1. Address — field validator for country normalization
    2. User    — nested model, computed initials field
    3. Order   — computed totals, model validator for duplicate products
"""
from datetime import datetime
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, EmailStr, Field, computed_field, field_validator, model_validator, ValidationError


# ---------------------------------------------------------------------------
# Exercise 1: Address
# ---------------------------------------------------------------------------


# Example usage:
#   addr = Address(street="123 Main St", city="NYC", country="us", postal_code="10001")
#   assert addr.country == "US"
class Address(BaseModel):
    street: str
    city: str
    country: str
    postal_code: str

    @field_validator("country", mode="before")
    @classmethod
    def validate(cls, v):
        return v.upper()


# ---------------------------------------------------------------------------
# Exercise 2: User
# ---------------------------------------------------------------------------


# Example usage:
#   user = User(id=1, name="John Doe", email="john@example.com", age=30, address=addr)
#   assert user.initials == "JD"
class User(BaseModel):
    id: int
    name: str = Field(min_length=2)
    email: EmailStr
    age: int = Field(ge=0, le=150)
    address: Address
    created_at: datetime = Field(default_factory=datetime.now)

    @computed_field
    @property
    def initials(self) -> str:
        return "".join(word[0].upper() for word in self.name.split())


# ---------------------------------------------------------------------------
# Exercise 3: OrderItem (complete — use as reference)
# ---------------------------------------------------------------------------


class OrderItem(BaseModel):
    """A single line item in an order."""

    product_id: int
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(gt=0)

    @computed_field  # type: ignore[misc]
    @property
    def total(self) -> Decimal:
        """Line item total = unit_price * quantity."""
        return self.unit_price * self.quantity


# ---------------------------------------------------------------------------
# Exercise 3: Order
# ---------------------------------------------------------------------------


# Example usage:
#   order = Order(
#       id=1, user_id=42,
#       items=[
#           OrderItem(product_id=1, quantity=2, unit_price=Decimal("9.99")),
#           OrderItem(product_id=2, quantity=1, unit_price=Decimal("4.99")),
#       ],
#       discount_pct=10.0,
#   )
#   assert order.subtotal == Decimal("24.97")
#   # total = 24.97 * 0.90 = 22.473
class Order(BaseModel):
    # YOUR CODE HERE
    id: int
    user_id: int
    items: list[OrderItem] = Field(default_factory=list, min_length=1)
    discount_pct: float = Field(ge=0.0, le=100.0, default=0.0)

    @computed_field()
    @property
    def subtotal(self) -> Decimal:
        return Decimal(sum(item.total for item in self.items))

    @computed_field()
    @property
    def total(self) -> Decimal:
        return self.subtotal * (Decimal("1") - Decimal(str(self.discount_pct)) / Decimal("100"))

    @model_validator(mode="after")
    def validate(self) -> Self:
        ids = [item.product_id for item in self.items]

        if len(ids) != len(set(ids)):
            raise ValueError("duplicate product_id in items")

        return self
