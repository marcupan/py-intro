"""
Tests for Chapter 04: OOP and Classes.

Covers:
- Dunder methods (Vector class)
- @dataclass behaviour
- Inheritance and isinstance
- @classmethod / @staticmethod (Temperature)
- @property (Circle)
- Abstract classes (Shape / Rectangle)
- Protocol structural typing
- exercise Stack[T] dataclass
- exercise Point2D __eq__ and __lt__
"""

import math
import pytest

from chapters.ch04_oop_classes import (
    Animal,
    Circle,
    Color,
    Dog,
    Drawable,
    Duck,
    Flyable,
    Person,
    Point,
    Point2D,
    Rectangle,
    Shape,
    Square,
    Stack,
    Team,
    Temperature,
    Triangle,
    Vector,
)


# ---------------------------------------------------------------------------
# Person — basic class
# ---------------------------------------------------------------------------

class TestPerson:
    def test_greet(self) -> None:
        p = Person("Alice", 30)
        assert "Alice" in p.greet()
        assert "30" in p.greet()

    def test_birthday_increments_age(self) -> None:
        p = Person("Bob", 25)
        p.birthday()
        assert p.age == 26

    def test_class_variable_shared(self) -> None:
        p1 = Person("A", 1)
        p2 = Person("B", 2)
        assert p1.species == p2.species == "Homo sapiens"


# ---------------------------------------------------------------------------
# Vector — dunder methods
# ---------------------------------------------------------------------------

class TestVector:
    def test_str(self) -> None:
        v = Vector(1.0, 2.0)
        assert "1.0" in str(v) and "2.0" in str(v)

    def test_repr(self) -> None:
        v = Vector(3.0, 4.0)
        r = repr(v)
        assert "Vector" in r

    def test_len(self) -> None:
        assert len(Vector(1, 2)) == 2

    def test_eq_same(self) -> None:
        assert Vector(1, 2) == Vector(1, 2)

    def test_eq_different(self) -> None:
        assert Vector(1, 2) != Vector(3, 4)

    def test_eq_non_vector(self) -> None:
        assert Vector(1, 2) != "not a vector"

    def test_add(self) -> None:
        result = Vector(1, 2) + Vector(3, 4)
        assert result == Vector(4, 6)

    def test_mul_scalar(self) -> None:
        result = Vector(1, 2) * 3
        assert result == Vector(3, 6)

    def test_rmul_scalar(self) -> None:
        # 2 * v — right multiplication
        result = 2 * Vector(1, 2)
        assert result == Vector(2, 4)

    def test_abs_magnitude(self) -> None:
        assert abs(Vector(3, 4)) == pytest.approx(5.0)

    def test_lt_enables_sorting(self) -> None:
        v1 = Vector(1, 0)     # magnitude 1
        v2 = Vector(3, 4)     # magnitude 5
        v3 = Vector(0, 2)     # magnitude 2
        assert sorted([v2, v3, v1]) == [v1, v3, v2]


# ---------------------------------------------------------------------------
# Point — @dataclass
# ---------------------------------------------------------------------------

class TestPointDataclass:
    def test_repr_auto_generated(self) -> None:
        p = Point(1.0, 2.0)
        assert "Point" in repr(p)
        assert "1.0" in repr(p)

    def test_eq_auto_generated(self) -> None:
        assert Point(1.0, 2.0) == Point(1.0, 2.0)
        assert Point(1.0, 2.0) != Point(3.0, 4.0)

    def test_distance_to(self) -> None:
        p1 = Point(0.0, 0.0)
        p2 = Point(3.0, 4.0)
        assert p1.distance_to(p2) == pytest.approx(5.0)


# ---------------------------------------------------------------------------
# Color — frozen @dataclass
# ---------------------------------------------------------------------------

class TestColorFrozen:
    def test_to_hex_red(self) -> None:
        assert Color(255, 0, 0).to_hex() == "#ff0000"

    def test_to_hex_green(self) -> None:
        assert Color(0, 255, 0).to_hex() == "#00ff00"

    def test_to_hex_black(self) -> None:
        assert Color(0, 0, 0).to_hex() == "#000000"

    def test_frozen_raises_on_mutation(self) -> None:
        from dataclasses import FrozenInstanceError
        c = Color(255, 0, 0)
        with pytest.raises(FrozenInstanceError):
            c.r = 128  # type: ignore[misc]

    def test_frozen_is_hashable(self) -> None:
        # Frozen dataclass can be used as dict key or in a set
        color_set = {Color(255, 0, 0), Color(0, 255, 0)}
        assert len(color_set) == 2


# ---------------------------------------------------------------------------
# Team — dataclass with default_factory
# ---------------------------------------------------------------------------

class TestTeamDataclass:
    def test_separate_member_lists(self) -> None:
        a = Team("Alpha")
        b = Team("Beta")
        a.add_member("Alice")
        assert b.members == []   # not shared

    def test_add_member(self) -> None:
        t = Team("Gamma")
        t.add_member("Charlie")
        t.add_member("Dave")
        assert t.members == ["Charlie", "Dave"]


# ---------------------------------------------------------------------------
# Inheritance
# ---------------------------------------------------------------------------

class TestInheritance:
    def test_dog_speak_overrides_animal(self) -> None:
        d = Dog("Rex", "Labrador")
        assert "Woof" in d.speak()

    def test_dog_inherits_name(self) -> None:
        d = Dog("Rex", "Labrador")
        assert d.name == "Rex"

    def test_dog_has_breed(self) -> None:
        d = Dog("Rex", "Labrador")
        assert d.breed == "Labrador"

    def test_isinstance_checks_hierarchy(self) -> None:
        d = Dog("Rex", "Lab")
        assert isinstance(d, Dog)
        assert isinstance(d, Animal)

    def test_fetch(self) -> None:
        d = Dog("Rex", "Lab")
        result = d.fetch("ball")
        assert "Rex" in result and "ball" in result


# ---------------------------------------------------------------------------
# Multiple inheritance
# ---------------------------------------------------------------------------

class TestMultipleInheritance:
    def test_duck_speaks(self) -> None:
        duck = Duck("Donald")
        assert "Quack" in duck.speak()

    def test_duck_flies(self) -> None:
        duck = Duck("Donald")
        assert "flying" in duck.fly().lower()

    def test_duck_swims(self) -> None:
        duck = Duck("Donald")
        assert "swimming" in duck.swim().lower()

    def test_duck_is_all_types(self) -> None:
        duck = Duck("Donald")
        assert isinstance(duck, Animal)
        assert isinstance(duck, Flyable)

    def test_mro_order(self) -> None:
        # Duck should come before Animal in MRO
        mro_names = [cls.__name__ for cls in Duck.__mro__]
        assert mro_names.index("Duck") < mro_names.index("Animal")


# ---------------------------------------------------------------------------
# Temperature — @classmethod / @staticmethod
# ---------------------------------------------------------------------------

class TestTemperature:
    def test_from_fahrenheit_boiling(self) -> None:
        t = Temperature.from_fahrenheit(212)
        assert t.celsius == pytest.approx(100.0)

    def test_from_fahrenheit_freezing(self) -> None:
        t = Temperature.from_fahrenheit(32)
        assert t.celsius == pytest.approx(0.0)

    def test_from_kelvin_boiling(self) -> None:
        t = Temperature.from_kelvin(373.15)
        assert t.celsius == pytest.approx(100.0)

    def test_static_celsius_to_fahrenheit(self) -> None:
        assert Temperature.celsius_to_fahrenheit(0) == pytest.approx(32.0)
        assert Temperature.celsius_to_fahrenheit(100) == pytest.approx(212.0)

    def test_classmethod_returns_temperature_instance(self) -> None:
        t = Temperature.from_fahrenheit(32)
        assert isinstance(t, Temperature)


# ---------------------------------------------------------------------------
# Circle — @property
# ---------------------------------------------------------------------------

class TestCircleProperty:
    def test_radius_getter(self) -> None:
        c = Circle(5.0)
        assert c.radius == 5.0

    def test_radius_setter(self) -> None:
        c = Circle(5.0)
        c.radius = 10.0
        assert c.radius == 10.0

    def test_radius_setter_rejects_negative(self) -> None:
        c = Circle(5.0)
        with pytest.raises(ValueError):
            c.radius = -1.0

    def test_area_computed(self) -> None:
        c = Circle(5.0)
        assert c.area == pytest.approx(math.pi * 25)

    def test_area_is_read_only(self) -> None:
        c = Circle(5.0)
        with pytest.raises(AttributeError):
            c.area = 100  # type: ignore[misc]

    def test_diameter(self) -> None:
        c = Circle(3.0)
        assert c.diameter == pytest.approx(6.0)


# ---------------------------------------------------------------------------
# Rectangle — abstract class
# ---------------------------------------------------------------------------

class TestAbstractShape:
    def test_rectangle_area(self) -> None:
        r = Rectangle(4, 6)
        assert r.area() == pytest.approx(24.0)

    def test_rectangle_perimeter(self) -> None:
        r = Rectangle(4, 6)
        assert r.perimeter() == pytest.approx(20.0)

    def test_describe_contains_class_name(self) -> None:
        r = Rectangle(4, 6)
        assert "Rectangle" in r.describe()

    def test_cannot_instantiate_shape(self) -> None:
        with pytest.raises(TypeError):
            Shape()  # type: ignore[abstract]


# ---------------------------------------------------------------------------
# Protocol — structural typing
# ---------------------------------------------------------------------------

class TestProtocol:
    def test_square_satisfies_drawable(self) -> None:
        s = Square(4)
        result = s.draw()
        assert "4" in result

    def test_triangle_satisfies_drawable(self) -> None:
        t = Triangle()
        result = t.draw()
        assert isinstance(result, str)

    def test_runtime_isinstance_check(self) -> None:
        # @runtime_checkable enables isinstance at runtime
        assert isinstance(Square(3), Drawable)
        assert isinstance(Triangle(), Drawable)


# ---------------------------------------------------------------------------
# Exercise 1: Stack
# ---------------------------------------------------------------------------

class TestStackExercise:
    """Stack[T] — LIFO dataclass with push/pop/peek/is_empty/__len__."""

    def test_push_and_pop(self) -> None:
        s: Stack[int] = Stack()
        s.push(1)
        s.push(2)
        assert s.pop() == 2
        assert s.pop() == 1

    def test_peek_does_not_remove(self) -> None:
        s: Stack[int] = Stack()
        s.push(42)
        assert s.peek() == 42
        assert s.peek() == 42   # still there

    def test_is_empty_initially(self) -> None:
        s: Stack[str] = Stack()
        assert s.is_empty() is True

    def test_is_not_empty_after_push(self) -> None:
        s: Stack[str] = Stack()
        s.push("x")
        assert s.is_empty() is False

    def test_is_empty_after_pop_all(self) -> None:
        s: Stack[int] = Stack()
        s.push(1)
        s.pop()
        assert s.is_empty() is True

    def test_len(self) -> None:
        s: Stack[int] = Stack()
        assert len(s) == 0
        s.push(1)
        assert len(s) == 1
        s.push(2)
        assert len(s) == 2
        s.pop()
        assert len(s) == 1

    def test_pop_empty_raises_index_error(self) -> None:
        s: Stack[int] = Stack()
        with pytest.raises(IndexError):
            s.pop()

    def test_peek_empty_raises_index_error(self) -> None:
        s: Stack[int] = Stack()
        with pytest.raises(IndexError):
            s.peek()

    def test_generic_string_stack(self) -> None:
        s: Stack[str] = Stack()
        s.push("hello")
        s.push("world")
        assert s.pop() == "world"

    def test_lifo_order(self) -> None:
        s: Stack[int] = Stack()
        for i in range(5):
            s.push(i)
        result = [s.pop() for _ in range(5)]
        assert result == [4, 3, 2, 1, 0]


# ---------------------------------------------------------------------------
# Exercise 2: Point2D
# ---------------------------------------------------------------------------

class TestPoint2DExercise:
    """Point2D — __eq__ compares coordinates; __lt__ compares by distance from origin."""

    def test_eq_same_coordinates(self) -> None:
        assert Point2D(1.0, 2.0) == Point2D(1.0, 2.0)

    def test_eq_different_coordinates(self) -> None:
        assert Point2D(1.0, 2.0) != Point2D(3.0, 4.0)

    def test_eq_non_point(self) -> None:
        p = Point2D(1.0, 2.0)
        assert p != "not a point"

    def test_lt_by_distance(self) -> None:
        # distance of (1,0) = 1.0; distance of (3,4) = 5.0
        assert Point2D(1.0, 0.0) < Point2D(3.0, 4.0)

    def test_not_lt_when_further(self) -> None:
        assert not (Point2D(3.0, 4.0) < Point2D(1.0, 0.0))

    def test_sorting(self) -> None:
        points = [Point2D(3.0, 4.0), Point2D(1.0, 0.0), Point2D(0.0, 2.0)]
        result = sorted(points)
        # distances: 5.0, 1.0, 2.0 → sorted: 1.0, 2.0, 5.0
        assert result[0] == Point2D(1.0, 0.0)
        assert result[-1] == Point2D(3.0, 4.0)
