"""
Chapter 04: OOP and Classes
============================
Python classes from a JS/TS developer's perspective.
Key differences: explicit `self`, dataclasses, multiple inheritance,
Protocol for structural typing, and rich dunder method support.
"""

from __future__ import annotations

import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Generic, Protocol, TypeVar, runtime_checkable

T = TypeVar("T")


# ---------------------------------------------------------------------------
# 1. Basic class definition — __init__ and self
# ---------------------------------------------------------------------------
# JS: class Person { constructor(name, age) { this.name = name; } }
# Python: __init__ plays the same role; self is EXPLICIT (unlike JS `this`)

class Person:
    """Represents a person with a name and age."""

    # Class variable — shared across all instances (like JS static property)
    species: str = "Homo sapiens"

    def __init__(self, name: str, age: int) -> None:
        # Instance variables — must be assigned via self
        self.name = name
        self.age = age

    def greet(self) -> str:
        """Return a greeting string."""
        # self is explicit — you CANNOT omit it (unlike JS where `this` is implicit)
        return f"Hi, I'm {self.name} and I'm {self.age} years old."

    def birthday(self) -> None:
        """Increment age by one year."""
        self.age += 1


alice = Person("Alice", 30)
print(alice.greet())
print(Person.species)  # class variable — access via class or instance


# ---------------------------------------------------------------------------
# 2. Dunder / magic methods — operator overloading
# ---------------------------------------------------------------------------
# JS: Symbol.iterator, valueOf, toString exist but are rarely used.
# Python: dunder methods are first-class and widely used.

class Vector:
    """2D vector with operator overloading via dunder methods."""

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __str__(self) -> str:
        """Called by str() and print() — like JS .toString()."""
        return f"Vector({self.x}, {self.y})"

    def __repr__(self) -> str:
        """
        Unambiguous developer representation — called in REPL.
        The convention is that repr output clearly identifies the object.
        """
        return f"Vector(x={self.x!r}, y={self.y!r})"

    def __len__(self) -> int:
        """Called by len() — JS has no equivalent dunder."""
        return 2  # a 2D vector always has 2 components

    def __eq__(self, other: object) -> bool:
        """Called by == operator — JS uses valueOf() or Symbol.toPrimitive."""
        if not isinstance(other, Vector):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __lt__(self, other: Vector) -> bool:
        """Called by < — enables sorting; Python uses this for all comparisons."""
        return (self.x ** 2 + self.y ** 2) < (other.x ** 2 + other.y ** 2)

    def __add__(self, other: Vector) -> Vector:
        """Called by + operator — component-wise addition."""
        return Vector(self.x + other.x, self.y + other.y)

    def __mul__(self, scalar: float) -> Vector:
        """Scalar multiplication: v * 2."""
        return Vector(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: float) -> Vector:
        """Right multiplication: 2 * v — called when left side doesn't support *."""
        return self.__mul__(scalar)

    def __abs__(self) -> float:
        """Called by abs() — returns magnitude."""
        return (self.x ** 2 + self.y ** 2) ** 0.5


v1 = Vector(1, 2)
v2 = Vector(3, 4)
print(v1 + v2)  # Vector(4, 6)
print(v1 == Vector(1, 2))  # True
print(sorted([v2, v1]))  # sorts by magnitude
print(abs(v2))  # 5.0


# ---------------------------------------------------------------------------
# 3. @dataclass — automatic __init__, __repr__, __eq__
# ---------------------------------------------------------------------------
# JS/TS: class with readonly fields or a plain interface.
# Python @dataclass generates boilerplate automatically.

@dataclass
class Point:
    """2D point — dataclass generates __init__, __repr__, __eq__ automatically."""
    x: float
    y: float

    def distance_to(self, other: Point) -> float:
        """Euclidean distance to another point."""
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


p1 = Point(0.0, 0.0)
p2 = Point(3.0, 4.0)
print(p1)  # Point(x=0.0, y=0.0) — __repr__ for free
print(p1 == Point(0.0, 0.0))  # True — __eq__ for free
print(p1.distance_to(p2))  # 5.0


# frozen=True — makes instances immutable (like Object.freeze in JS)
@dataclass(frozen=True)
class Color:
    """Immutable RGB color — frozen dataclass behaves like a const struct."""
    r: int
    g: int
    b: int

    def to_hex(self) -> str:
        """Return hex color string."""
        return f"#{self.r:02x}{self.g:02x}{self.b:02x}"


red = Color(255, 0, 0)
# red.r = 128  # FrozenInstanceError — cannot mutate frozen dataclass
print(red.to_hex())  # "#ff0000"


# Mutable field defaults — use field(default_factory=...) to avoid shared state
# (common Python gotcha: using [] as default creates ONE list shared by all instances)
@dataclass
class Team:
    """Team with a mutable list of members."""
    name: str
    members: list[str] = field(default_factory=list)  # correct pattern

    # members: list[str] = []  # WRONG — shared mutable default!

    def add_member(self, member: str) -> None:
        """Add a member to the team."""
        self.members.append(member)


team_a = Team("Alpha")
team_b = Team("Beta")
team_a.add_member("Alice")
print(team_a.members)  # ['Alice']
print(team_b.members)  # []  — separate list per instance


# ---------------------------------------------------------------------------
# 4. Inheritance and super()
# ---------------------------------------------------------------------------
# JS: class Child extends Parent { constructor() { super(); } }
# Python: class Child(Parent): and super().__init__()

class Animal:
    """Base class for animals."""

    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> str:
        """Return the animal's sound — meant to be overridden."""
        return f"{self.name} makes a sound"

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.name!r})"


class Dog(Animal):
    """Dog inherits from Animal and overrides speak()."""

    def __init__(self, name: str, breed: str) -> None:
        super().__init__(name)  # call parent __init__
        self.breed = breed

    def speak(self) -> str:
        """Override parent method."""
        return f"{self.name} says: Woof!"

    def fetch(self, item: str) -> str:
        """Dog-specific method."""
        return f"{self.name} fetched the {item}!"


dog = Dog("Rex", "Labrador")
print(dog.speak())  # "Rex says: Woof!"
print(dog.fetch("ball"))
print(isinstance(dog, Animal))  # True — isinstance checks the full MRO


# ---------------------------------------------------------------------------
# 5. Multiple inheritance and MRO
# ---------------------------------------------------------------------------
# JS: no multiple inheritance (single prototype chain)
# Python: C3 linearisation determines method resolution order (MRO)

class Flyable:
    """Mixin that adds fly behaviour."""

    def fly(self) -> str:
        return f"{self.__class__.__name__} is flying"


class Swimmable:
    """Mixin that adds swim behaviour."""

    def swim(self) -> str:
        return f"{self.__class__.__name__} is swimming"


class Duck(Animal, Flyable, Swimmable):
    """Duck can do everything — multiple inheritance via mixins."""

    def speak(self) -> str:
        return f"{self.name} says: Quack!"


donald = Duck("Donald")
print(donald.speak())
print(donald.fly())
print(donald.swim())
# Method Resolution Order — left to right, depth first, no duplicates
print(Duck.__mro__)


# ---------------------------------------------------------------------------
# 6. @classmethod and @staticmethod
# ---------------------------------------------------------------------------
# JS: static method/property inside class body — similar but no @classmethod

class Temperature:
    """Temperature with factory class methods."""

    def __init__(self, celsius: float) -> None:
        self.celsius = celsius

    @classmethod
    def from_fahrenheit(cls, f: float) -> Temperature:
        """
        Factory method — receives the class as first arg (cls).
        JS equivalent: static fromFahrenheit(f) { return new Temperature(...); }
        Classmethod works correctly with subclasses (cls is the subclass).
        """
        return cls((f - 32) * 5 / 9)

    @classmethod
    def from_kelvin(cls, k: float) -> Temperature:
        """Factory from Kelvin."""
        return cls(k - 273.15)

    @staticmethod
    def celsius_to_fahrenheit(c: float) -> float:
        """
        Pure utility — no access to class or instance.
        JS: static method without `this` usage.
        Use @staticmethod when the logic belongs conceptually to the class
        but doesn't need cls or self.
        """
        return c * 9 / 5 + 32

    def __repr__(self) -> str:
        return f"Temperature({self.celsius:.2f}°C)"


t1 = Temperature.from_fahrenheit(212)
print(t1)  # Temperature(100.00°C)
print(Temperature.celsius_to_fahrenheit(100))  # 212.0


# ---------------------------------------------------------------------------
# 7. @property — computed attributes with getter/setter
# ---------------------------------------------------------------------------
# JS: get name() { ... } set name(v) { ... }  — same concept, different syntax

class Circle:
    """Circle with radius validation via @property."""

    def __init__(self, radius: float) -> None:
        self._radius = radius  # _ prefix = private by convention

    @property
    def radius(self) -> float:
        """Getter — access as circle.radius (no parentheses)."""
        return self._radius

    @radius.setter
    def radius(self, value: float) -> None:
        """Setter — validates before assigning."""
        if value < 0:
            raise ValueError(f"Radius cannot be negative, got {value}")
        self._radius = value

    @property
    def area(self) -> float:
        """Computed property — no setter needed (read-only)."""
        import math
        return math.pi * self._radius ** 2

    @property
    def diameter(self) -> float:
        """Read-only computed property."""
        return self._radius * 2


c = Circle(5.0)
print(c.radius)  # 5.0  — calls getter
c.radius = 10.0  # calls setter
print(c.area)  # 314.159...


# c.area = 100       # AttributeError — no setter defined


# ---------------------------------------------------------------------------
# 8. Abstract classes — enforce interface contracts
# ---------------------------------------------------------------------------
# JS/TS: abstract class or interface (TS only, not runtime-enforced)
# Python: ABC is runtime-enforced — cannot instantiate abstract class

class Shape(ABC):
    """Abstract base class — cannot be instantiated directly."""

    @abstractmethod
    def area(self) -> float:
        """Subclasses MUST implement this or they remain abstract."""
        ...

    @abstractmethod
    def perimeter(self) -> float:
        """Subclasses MUST implement this."""
        ...

    def describe(self) -> str:
        """Concrete method — uses abstract methods."""
        return f"{type(self).__name__}: area={self.area():.2f}, perimeter={self.perimeter():.2f}"


class Rectangle(Shape):
    """Concrete rectangle — implements all abstract methods."""

    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)


rect = Rectangle(4, 6)
print(rect.describe())


# Shape()  # TypeError: Can't instantiate abstract class Shape


# ---------------------------------------------------------------------------
# 9. Protocol — structural typing (duck typing with type hints)
# ---------------------------------------------------------------------------
# TS: interface Drawable { draw(): void; }  — structural typing is default in TS
# Python: Protocol enables structural typing (opt-in, unlike nominal ABC)
# Key difference from ABC: the class does NOT need to inherit from Protocol.

@runtime_checkable  # enables isinstance() checks at runtime
class Drawable(Protocol):
    """Structural interface — any class with a draw() method satisfies this."""

    def draw(self) -> str:
        ...


class Square:
    """Square doesn't inherit Drawable but satisfies the Protocol structurally."""

    def __init__(self, side: float) -> None:
        self.side = side

    def draw(self) -> str:
        return f"Square(side={self.side})"


class Triangle:
    """Triangle also satisfies Drawable."""

    def draw(self) -> str:
        return "Triangle"


def render(shape: Drawable) -> None:
    """Accepts anything that has a draw() method — duck typing with type safety."""
    print(shape.draw())


render(Square(5))  # works — Square has draw()
render(Triangle())  # works — Triangle has draw()
# isinstance check works because @runtime_checkable
print(isinstance(Square(3), Drawable))  # True


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

# TODO: Exercise 1 — implement a generic Stack dataclass
# Requirements:
#   - Generic[T]: Stack[int], Stack[str] etc.
#   - push(item: T) -> None
#   - pop() -> T  (raise IndexError if empty)
#   - peek() -> T (raise IndexError if empty — does NOT remove item)
#   - is_empty() -> bool
#   - __len__() -> int

@dataclass
class Stack(Generic[T]):
    """
    LIFO stack dataclass.
    """

    _items: list[T] = field(default_factory=list)

    def push(self, item: T) -> None:
        """Push item onto the top of the stack."""

        self._items.append(item)

    def pop(self) -> T:
        """Remove and return the top item. Raise IndexError if empty."""

        if self.is_empty():
            raise IndexError("pop from empty stack")

        return self._items.pop()

    def peek(self) -> T:
        """Return top item without removing it. Raise IndexError if empty."""

        if self.is_empty():
            raise IndexError("peek from empty stack")

        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True if the stack has no items."""

        return len(self._items) == 0

    def __len__(self) -> int:
        """Return the number of items in the stack."""

        return len(self._items)


# TODO: Exercise 2 — implement __eq__ and __lt__ for Point2D to enable sorting
# Requirements:
#   - __eq__: two points are equal if x and y are equal
#   - __lt__: compare by distance from origin (sqrt(x^2 + y^2))
#   - After implementation, sorted([Point2D(3,4), Point2D(1,0)]) should work

@dataclass(eq=False, order=False)
class Point2D:
    """
    2D point with custom equality and ordering.
    """
    x: float
    y: float

    def __eq__(self, other: object) -> bool:
        """Two points are equal if their x and y coordinates match."""

        if not isinstance(other, Point2D):
            return NotImplemented

        return self.x == other.x and self.y == other.y

    def __lt__(self, other: "Point2D") -> bool:
        """Compare by distance from origin (sqrt(x^2 + y^2))."""

        if not isinstance(other, Point2D):
            return NotImplemented

        self_dist_sq = self.x ** 2 + self.y ** 2
        other_dist_sq = other.x ** 2 + other.y ** 2

        return self_dist_sq < other_dist_sq


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Chapter 04: OOP and Classes")
    print("=" * 60)

    print("\n--- Basic class ---")
    p = Person("Bob", 25)
    print(p.greet())
    p.birthday()
    print(f"After birthday: {p.age}")

    print("\n--- Vector dunder methods ---")
    v_a = Vector(1, 2)
    v_b = Vector(3, 4)
    print(v_a + v_b)
    print(v_a == Vector(1, 2))
    print(sorted([v_b, v_a]))
    print(abs(v_b))
    print(2 * v_a)

    print("\n--- dataclass ---")
    pt = Point(3.0, 4.0)
    print(pt)
    print(pt.distance_to(Point(0.0, 0.0)))

    print("\n--- frozen dataclass ---")
    print(Color(0, 255, 0).to_hex())

    print("\n--- Inheritance ---")
    d = Dog("Buddy", "Poodle")
    print(d.speak())
    print(d.fetch("stick"))

    print("\n--- Multiple inheritance MRO ---")
    duck = Duck("Daffy")
    print(duck.speak())
    print(duck.fly())
    print(duck.swim())

    print("\n--- classmethod / staticmethod ---")
    t = Temperature.from_kelvin(373.15)
    print(t)

    print("\n--- @property ---")
    circle = Circle(3.0)
    print(f"radius={circle.radius}, area={circle.area:.2f}")

    print("\n--- Abstract class ---")
    r = Rectangle(5, 3)
    print(r.describe())

    print("\n--- Protocol ---")
    render(Square(4))
    render(Triangle())

    # === Exercise 1: Stack ===

    # Example 1: Basic operations (push and pop)
    stack = Stack[int]()
    stack.push(1)
    stack.push(2)
    print(stack.pop())  # Output: 2

    # Example 2: Peek without removing and length check
    history = Stack[str]()
    history.push("google.com")
    history.push("youtube.com")
    print(history.peek())  # Output: youtube.com
    print(len(history))  # Output: 2

    # === Exercise 2: Point2D ===

    # Example 1: Equality check (__eq__)
    a = Point2D(5, 5)
    b = Point2D(5, 5)
    c = Point2D(1, 2)
    print(a == b)  # Output: True
    print(a == c)  # Output: False

    # Example 2: Comparison and sorting (__lt__)
    p_far = Point2D(10, 10)
    p_near = Point2D(0, 1)
    print(p_near < p_far)  # Output: True

    print(sorted([p_far, p_near]))
    # Output: [Point2D(x=0.0, y=1.0), Point2D(x=10.0, y=10.0)]

    print("\nRun tests: uv run pytest tests/test_ch04.py")

    sys.exit(0)
