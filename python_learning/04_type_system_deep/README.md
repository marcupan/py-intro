# Project 04: Type System Deep Dive

A deep dive into Pydantic v2 — validators, computed fields, and model composition.

## What You'll Build

Pydantic models for a simple e-commerce domain:

- `Address` — with automatic country uppercasing
- `User` — with email validation and a computed `initials` field
- `Order` / `OrderItem` — with computed totals and a cross-field validator that rejects duplicate products

## Concepts Covered

| Concept | Pydantic API |
|---|---|
| Basic model | `BaseModel`, `Field(gt=0, min_length=2)` |
| Email validation | `EmailStr` (requires `email-validator`) |
| Field validators | `@field_validator("field", mode="before")` |
| Model validators | `@model_validator(mode="after")` |
| Computed fields | `@computed_field` + `@property` |
| Decimal precision | `from decimal import Decimal` |
| Annotated types | `Annotated[str, Field(...)]` |

## Setup

```bash
uv sync
```

## What to Implement

Open `src/type_system/models.py` and implement the three `# TODO` exercises:

1. **Exercise 1 — `Address`** — four fields (`street`, `city`, `country`, `postal_code`), with a `@field_validator` that auto-uppercases `country`
2. **Exercise 2 — `User`** — six fields including `EmailStr` and nested `Address`, with a `@computed_field` that returns the user's initials (first letter of each name word)
3. **Exercise 3 — `Order`** — wraps a list of `OrderItem`, with `@computed_field` for `subtotal` and `total` (after discount), and a `@model_validator` that raises `ValueError` if any `product_id` appears more than once

`OrderItem` is already implemented — use it as a reference.

## Running Tests

```bash
uv run pytest
uv run pytest -v
```

## Key Takeaways

- Pydantic v2 is ~5-10x faster than v1 and has a cleaner validator API
- `@field_validator(mode="before")` runs before type coercion — good for normalization
- `@computed_field` + `@property` replaces v1's `@validator` + `@root_validator` for derived fields
- `Decimal` is the correct type for money — never use `float` for financial calculations
- `model_validator(mode="after")` receives the fully constructed model — use for cross-field checks
