"""
Chapter 09: Type Hints & Pydantic
==================================
Python's type system and runtime validation from a JS/TS developer's perspective.

Key insight: Python type hints are like TypeScript — they are hints for static
analysis tools (mypy, pyright) and are NOT enforced at runtime by default.
Pydantic bridges the gap: it enforces types at runtime, similar to Zod in JS.

  TypeScript + Zod ≈ Python type hints + Pydantic
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from typing import Any, Final, Literal, Optional, Self, TypeAlias, TypeVar, Union

from pydantic import BaseModel, computed_field, field_validator, model_validator
from typing import TypedDict

# ---------------------------------------------------------------------------
# 1. Basic type hints — int, str, bool, float, None
# ---------------------------------------------------------------------------
# JS/TS: let name: string = "Alice"; let age: number = 30;
# Python: name: str = "Alice"; age: int = 30

name: str = "Alice"
age: int = 30
price: float = 9.99
active: bool = True
nothing: None = None


def greet(name: str, times: int = 1) -> str:
    """Return a greeting repeated `times` times."""
    return (f"Hello, {name}! " * times).strip()


# ---------------------------------------------------------------------------
# 2. Generic types — list, dict, tuple, set
# ---------------------------------------------------------------------------
# JS/TS: string[], Record<string, number>, [number, string], Set<string>
# Python 3.9+: list[str], dict[str, int], tuple[int, str], set[str]

scores: list[int] = [95, 87, 73]
metadata: dict[str, int] = {"clicks": 10, "views": 250}
point: tuple[int, int] = (3, 7)
named_pair: tuple[int, str] = (42, "answer")
tags: set[str] = {"python", "typing", "pydantic"}

# Nested generics
nested: dict[str, list[int]] = {"evens": [2, 4, 6], "odds": [1, 3, 5]}

# ---------------------------------------------------------------------------
# 3. Optional — str | None (Python 3.10+) vs old Optional[str]
# ---------------------------------------------------------------------------
# JS/TS: string | null | undefined
# Python 3.10+: str | None  (preferred, cleaner)
# Old style:    Optional[str]  (still works, means exactly str | None)

modern_optional: str | None = None  # preferred in Python 3.10+
legacy_optional: Optional[str] = None  # equivalent, from typing module


def find_user(user_id: int) -> str | None:
    """Return user name or None if not found."""
    users: dict[int, str] = {1: "Alice", 2: "Bob"}
    return users.get(user_id)


# ---------------------------------------------------------------------------
# 4. Union — int | str (3.10+) vs old Union[int, str]
# ---------------------------------------------------------------------------
# JS/TS: number | string
# Python 3.10+: int | str
# Old style:    Union[int, str]

FlexibleId: TypeAlias = int | str  # Python 3.10+ union syntax
LegacyFlexId: TypeAlias = Union[int, str]  # old style — equivalent


def normalize_id(id_val: int | str) -> str:
    """Convert any id form to a string."""
    return str(id_val)


# ---------------------------------------------------------------------------
# 5. Callable — type hint for functions
# ---------------------------------------------------------------------------
# JS/TS: (x: number, y: string) => boolean
# Python: Callable[[int, str], bool]

Predicate: TypeAlias = Callable[[int], bool]
Transformer: TypeAlias = Callable[[str, int], str]


def apply_filter(items: list[int], predicate: Callable[[int], bool]) -> list[int]:
    """Return items for which predicate returns True."""
    return [item for item in items if predicate(item)]


def apply_transform(value: str, count: int, fn: Callable[[str, int], str]) -> str:
    """Apply a transformation function to a value."""
    return fn(value, count)


# ---------------------------------------------------------------------------
# 6. TypeVar — generic functions
# ---------------------------------------------------------------------------
# JS/TS: function identity<T>(x: T): T { return x; }
# Python: T = TypeVar("T"); def identity(x: T) -> T: return x

T = TypeVar("T")
K = TypeVar("K")
V = TypeVar("V")


def identity(value: T) -> T:
    """Return the value unchanged — illustrates generic type variable."""
    return value


def get_or_default(mapping: dict[K, V], key: K, default: V) -> V:
    """Return mapping[key] or default if key is absent."""
    return mapping.get(key, default)  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# 7. TypedDict — typed dictionary (structural typing, no runtime validation)
# ---------------------------------------------------------------------------
# JS/TS: interface Config { url: string; port: number; }
# Python: class Config(TypedDict): url: str; port: int
#
# TypedDict is purely for type checkers — NO runtime enforcement.
# Use when you have plain dicts that must satisfy a shape (e.g. JSON responses).

class Config(TypedDict):
    url: str
    port: int


class PartialConfig(TypedDict, total=False):
    """total=False makes all keys optional — like Partial<Config> in TS."""
    url: str
    port: int
    debug: bool


def build_url(config: Config) -> str:
    """Build a URL string from a Config TypedDict."""
    return f"http://{config['url']}:{config['port']}"


# ---------------------------------------------------------------------------
# 8. Literal — restrict to specific values
# ---------------------------------------------------------------------------
# JS/TS: type Method = "get" | "post" | "put" | "delete"
# Python: Literal["get", "post", "put", "delete"]

HttpMethod: TypeAlias = Literal["get", "post", "put", "delete"]
LogLevel: TypeAlias = Literal["debug", "info", "warning", "error"]


def make_request(url: str, method: HttpMethod = "get") -> str:
    """Simulate making an HTTP request with a validated method."""
    return f"{method.upper()} {url}"


def log(message: str, level: LogLevel = "info") -> str:
    """Format a log message with a level prefix."""
    return f"[{level.upper()}] {message}"


# ---------------------------------------------------------------------------
# 9. TypeAlias — name a complex type for reuse
# ---------------------------------------------------------------------------
# JS/TS: type JsonValue = string | number | boolean | null | JsonObject | JsonArray
# Python: JsonValue: TypeAlias = str | int | float | bool | None | dict | list

JsonValue: TypeAlias = str | int | float | bool | None
JsonDict: TypeAlias = dict[str, JsonValue]
JsonList: TypeAlias = list[JsonValue]

# Type alias makes complex signatures readable
Headers: TypeAlias = dict[str, str]
QueryParams: TypeAlias = dict[str, str | int]


def build_request_headers(auth_token: str | None = None) -> Headers:
    """Build standard request headers."""
    headers: Headers = {"Content-Type": "application/json"}
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    return headers


# ---------------------------------------------------------------------------
# 10. Self type — return type for method chaining
# ---------------------------------------------------------------------------
# JS/TS: class Builder { add(x: string): this { ... } }
# Python: from typing import Self; def add(self, x: str) -> Self: ...

class QueryBuilder:
    """Demonstrates the Self return type for fluent/builder interfaces."""

    def __init__(self) -> None:
        self._filters: list[str] = []
        self._limit: int = 100

    def where(self, condition: str) -> Self:
        """Add a filter condition — returns Self for chaining."""
        self._filters.append(condition)
        return self

    def limit(self, n: int) -> Self:
        """Set result limit — returns Self for chaining."""
        self._limit = n
        return self

    def build(self) -> str:
        """Compile to a query string."""
        where_clause = " AND ".join(self._filters) if self._filters else "1=1"
        return f"SELECT * FROM table WHERE {where_clause} LIMIT {self._limit}"

    def copy(self) -> Self:
        """Return a shallow copy of this builder."""
        new = self.__class__()
        new._filters = self._filters.copy()
        new._limit = self._limit
        return new


# ---------------------------------------------------------------------------
# 11. Pydantic v2 BaseModel — runtime validation + type inference
# ---------------------------------------------------------------------------
# Pydantic ≈ Zod in JS:
#   Zod:    const UserSchema = z.object({ name: z.string(), age: z.number().int() })
#   Pydantic: class User(BaseModel): name: str; age: int
#
# Difference from TypedDict / dataclass:
#   TypedDict   — no runtime validation, just type hints
#   dataclass   — no runtime validation, generates __init__ / __repr__
#   Pydantic    — runtime validation + coercion + serialization

class Address(BaseModel):
    street: str
    city: str
    country: str = "UA"  # default value — like z.string().default("UA")


class User(BaseModel):
    id: int
    name: str
    email: str
    age: int
    address: Address | None = None  # nested model, optional


# Parsing a plain dict to a Pydantic model (like Zod's .parse())
user_data: dict[str, Any] = {
    "id": 1,
    "name": "Alice",
    "email": "alice@example.com",
    "age": 30,
    "address": {"street": "Khreshchatyk 1", "city": "Kyiv"},
}


# ---------------------------------------------------------------------------
# 12. Pydantic validators — @field_validator, @model_validator
# ---------------------------------------------------------------------------

class SignupForm(BaseModel):
    username: str
    email: str
    password: str
    confirm_password: str

    @field_validator("username")
    @classmethod
    def username_must_be_lowercase(cls, v: str) -> str:
        """Enforce lowercase usernames — like Zod's .transform()."""
        if not v.islower():
            raise ValueError("username must be lowercase")
        return v

    @field_validator("email")
    @classmethod
    def email_must_contain_at(cls, v: str) -> str:
        """Basic email check — Pydantic has EmailStr for full validation."""
        if "@" not in v:
            raise ValueError("invalid email address")
        return v.lower()

    @model_validator(mode="after")
    def passwords_must_match(self) -> Self:
        """Cross-field validation — check two fields agree."""
        if self.password != self.confirm_password:
            raise ValueError("passwords do not match")
        return self


# ---------------------------------------------------------------------------
# 13. Pydantic settings — brief overview
# ---------------------------------------------------------------------------
# In real projects use: from pydantic_settings import BaseSettings
#
# class AppSettings(BaseSettings):
#     database_url: str
#     debug: bool = False
#     max_workers: int = 4
#
#     model_config = SettingsConfigDict(env_file=".env")
#
# settings = AppSettings()  # reads from env vars / .env file automatically
#
# This replaces dotenv + manual os.getenv() calls — similar to t3-env in JS.


# ---------------------------------------------------------------------------
# 14. Pydantic vs dataclass vs TypedDict — when to use each
# ---------------------------------------------------------------------------
# | Feature              | TypedDict        | dataclass        | Pydantic         |
# |----------------------|------------------|------------------|------------------|
# | Runtime validation   | No               | No               | Yes              |
# | Coercion             | No               | No               | Yes (by default) |
# | Serialization        | Manual           | Manual           | .model_dump()    |
# | JSON parsing         | Manual           | Manual           | .model_validate()|
# | Default values       | No (total=False) | Yes              | Yes              |
# | Validators           | No               | Via __post_init__| @field_validator |
# | Performance          | Fastest          | Fast             | Slower (Rust v2) |
# | Use case             | Typed dicts,     | Internal data,   | API I/O, config, |
# |                      | JSON structures  | no validation    | settings         |

def demonstrate_pydantic_serialization() -> dict[str, Any]:
    """Show Pydantic model creation, validation, and serialization."""
    user = User.model_validate(user_data)

    # .model_dump() — like JSON.stringify but returns a dict
    as_dict = user.model_dump()

    # .model_dump_json() — returns a JSON string directly
    as_json: str = user.model_dump_json()

    return {"dict": as_dict, "json_length": len(as_json)}


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

# TODO: Exercise 1 — implement the Product model described below.
#
# Requirements:
#   - name: str, min_length=1
#   - price: float, gt=0
#   - category: Literal["electronics", "food", "clothing"]
#   - tags: list[str] = []
#   - computed_field price_with_tax -> float: price * 1.2
#
# class Product(BaseModel):
#     YOUR CODE HERE

class Product(BaseModel):
    """
    Exercise 1: Product model with validation and computed field.

    Replace the `raise NotImplementedError` body with a proper Pydantic model.
    """

    # Placeholder fields — remove and implement properly
    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)

    model_config: Any = {}  # type: ignore[assignment]

    name: str = ""
    price: float = 0.0
    category: str = ""
    tags: list[str] = []

    @computed_field  # type: ignore[prop-decorator]
    @property
    def price_with_tax(self) -> float:
        """Calculate price including a 20% tax."""

        return self.price * 1.2


def exercise_2_first_or_default(items: list[T], default: T) -> T:
    """
    Return the first element of `items`, or `default` if the list is empty.

    Examples:
        exercise_2_first_or_default([1, 2, 3], 0)  -> 1
        exercise_2_first_or_default([], 0)          -> 0
        exercise_2_first_or_default(["a"], "z")     -> "a"
        exercise_2_first_or_default([], "z")        -> "z"
    """

    if not items:
        return default

    return items[0]


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Chapter 09: Type Hints & Pydantic")
    print("=" * 60)

    print("\n--- Basic type hints ---")
    print(greet("Alice", 2))

    print("\n--- Generic types ---")
    print(f"scores: {scores}")
    print(f"tags: {tags}")

    print("\n--- Optional ---")
    print(f"find_user(1) = {find_user(1)}")
    print(f"find_user(99) = {find_user(99)}")

    print("\n--- Union ---")
    print(f"normalize_id(42) = {normalize_id(42)}")
    print(f"normalize_id('abc') = {normalize_id('abc')}")

    print("\n--- TypeVar ---")
    print(f"identity(42) = {identity(42)}")
    print(f"identity('hello') = {identity('hello')}")

    print("\n--- TypedDict ---")
    config: Config = {"url": "localhost", "port": 8080}
    print(f"build_url = {build_url(config)}")

    print("\n--- Literal ---")
    print(make_request("/api/users", "post"))
    print(log("Server started", "info"))

    print("\n--- QueryBuilder (Self) ---")
    qb = QueryBuilder().where("age > 18").where("active = 1").limit(10)
    print(qb.build())

    print("\n--- Pydantic model ---")
    user = User.model_validate(user_data)
    print(f"User: {user.name}, age={user.age}")
    print(f"City: {user.address.city if user.address else 'N/A'}")

    print("\n--- Pydantic serialization ---")
    result = demonstrate_pydantic_serialization()
    print(f"dict keys: {list(result['dict'].keys())}")
    print(f"json length: {result['json_length']}")

    print("\n--- Pydantic validator ---")
    from pydantic import ValidationError

    try:
        SignupForm(
            username="Alice",  # not lowercase — will raise
            email="alice@example.com",
            password="secret",
            confirm_password="secret",
        )
    except ValidationError as e:
        print(f"Validation error: {e.errors()[0]['msg']}")

    print("\nRun tests: uv run pytest tests/test_ch09.py")
    sys.exit(0)
