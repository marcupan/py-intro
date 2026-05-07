"""
Chapter 03: Data Structures
============================
Python's built-in collection types compared to their JS equivalents.
Key insight: Python has richer built-in collections; the standard
library's `collections` module adds even more specialised types.
"""

from __future__ import annotations

import sys
from collections import Counter, defaultdict, deque, namedtuple
from typing import NamedTuple

# ---------------------------------------------------------------------------
# 1. list — mutable, ordered sequence
# ---------------------------------------------------------------------------
# JS: Array — mostly equivalent, but Python list has no holes (sparse arrays)

fruits: list[str] = ["apple", "banana", "cherry"]

# Adding elements
fruits.append("date")  # add to end — like JS .push()
fruits.insert(1, "avocado")  # insert at index — like JS .splice(1, 0, "avocado")
fruits.extend(["elderberry", "fig"])  # add many — like JS .push(...items)

# Removing elements
fruits.remove("avocado")  # remove by value (first occurrence)
popped = fruits.pop()  # remove and return last — like JS .pop()
popped_at = fruits.pop(0)  # remove and return at index — like JS .splice(0,1)[0]

# Searching
idx = fruits.index("banana")  # raises ValueError if not found
count = fruits.count("banana")  # count occurrences
exists = "cherry" in fruits  # membership test — like JS .includes()

# Sorting (in-place vs returning new)
nums: list[int] = [3, 1, 4, 1, 5, 9, 2, 6]
nums.sort()  # in-place, modifies nums
sorted_copy = sorted(nums)  # returns NEW list, nums unchanged
desc = sorted(nums, reverse=True)
by_str_len = sorted(["banana", "fig", "apple"], key=len)

# List as stack (LIFO) — fast at both ends? Use deque for queue (see below)
stack: list[int] = []
stack.append(1)  # push
stack.append(2)
top = stack.pop()  # O(1) — fast

# ---------------------------------------------------------------------------
# 2. tuple — immutable ordered sequence
# ---------------------------------------------------------------------------
# JS has no direct equivalent — closest is Object.freeze([...]) but that's not idiomatic.
# Use tuples for: fixed-size collections, function return values, dict keys.

point: tuple[float, float] = (3.0, 4.0)
rgb: tuple[int, int, int] = (255, 128, 0)

# Tuples as dict keys (lists cannot be dict keys — unhashable)
distance_cache: dict[tuple[float, float], float] = {}
distance_cache[(0.0, 0.0)] = 0.0

# Single-element tuple — requires trailing comma (common gotcha)
single: tuple[int] = (42,)  # NOT (42) which is just int 42 in parentheses

# Unpacking is the same as list
x_coord, y_coord = point
print(x_coord, y_coord)

# Named access via index (fragile — prefer NamedTuple or dataclass)
print(point[0])  # less readable than point.x

# ---------------------------------------------------------------------------
# 3. dict — key-value mapping
# ---------------------------------------------------------------------------
# JS: object (string keys) or Map (any keys)
# Python dict: any hashable key, preserves insertion order (Python 3.7+)

user: dict[str, str | int] = {"name": "Alice", "age": 30, "role": "admin"}

# Safe access with default — JS: obj.key ?? default
age = user.get("age", 0)  # returns 0 if key missing (not KeyError)
missing = user.get("missing")  # returns None if key missing

# setdefault — get or initialize (useful for building groups)
user.setdefault("score", 100)  # sets only if key absent

# Iterating
for key in user:  # iterate keys (JS: for...in)
    print(key)

for value in user.values():  # iterate values
    print(value)

for key, value in user.items():  # iterate pairs — like JS Object.entries()
    print(f"{key}: {value}")

# Dict comprehension — like JS Object.fromEntries(arr.map(...))
squared: dict[int, int] = {n: n ** 2 for n in range(1, 6)}

# Nested dict (common for config / API responses)
config: dict[str, dict[str, int]] = {
    "database": {"port": 5432, "timeout": 30},
    "cache": {"port": 6379, "timeout": 5},
}
db_port = config["database"]["port"]
cache_timeout = config.get("cache", {}).get("timeout", 60)

# ---------------------------------------------------------------------------
# 4. Dict merging (Python 3.9+)
# ---------------------------------------------------------------------------
defaults: dict[str, int] = {"timeout": 30, "retries": 3}
overrides: dict[str, int] = {"timeout": 60, "max_connections": 10}

# Spread syntax — same as JS: { ...defaults, ...overrides }
merged_spread: dict[str, int] = {**defaults, **overrides}

# | operator (Python 3.9+) — cleaner
merged_pipe: dict[str, int] = defaults | overrides

# |= update in-place (Python 3.9+)
base: dict[str, int] = {"a": 1, "b": 2}
base |= {"b": 99, "c": 3}

# ---------------------------------------------------------------------------
# 5. set — unordered collection of unique hashable values
# ---------------------------------------------------------------------------
# JS: Set — similar but Python set has richer operator syntax

primes: set[int] = {2, 3, 5, 7, 11}
evens: set[int] = {2, 4, 6, 8, 10}

# Set operations — mathematical set algebra (no JS operator equivalent)
union = primes | evens  # all elements from both
intersection = primes & evens  # elements in both
difference = primes - evens  # in primes but not evens
sym_diff = primes ^ evens  # in exactly one set

# Membership test is O(1) — much faster than list.count()/list.index()
fast_lookup: set[str] = {"alice", "bob", "charlie"}
print("alice" in fast_lookup)  # True — O(1) hash lookup

# Deduplication
duplicates = [1, 2, 2, 3, 3, 3, 4]
unique = list(set(duplicates))  # order not guaranteed — sort if needed
unique_sorted = sorted(set(duplicates))

# ---------------------------------------------------------------------------
# 6. Named tuples — structured tuples with field names
# ---------------------------------------------------------------------------
# JS: no equivalent; closest is an object with fixed keys or a class instance

# Old-style namedtuple (still common in legacy code)
PointOld = namedtuple("PointOld", ["x", "y"])
p_old = PointOld(x=1.0, y=2.0)
print(p_old.x, p_old[0])  # accessible by name OR index


# New-style NamedTuple with type hints — prefer this
class Vector2D(NamedTuple):
    """2D vector with named fields and type hints."""
    x: float
    y: float
    label: str = "unnamed"  # default value supported


v = Vector2D(x=3.0, y=4.0)
print(v.x, v.y, v.label)
print(v._asdict())  # {'x': 3.0, 'y': 4.0, 'label': 'unnamed'}


# Useful as function return type — clearer than plain tuple
def get_bounds(numbers: list[float]) -> tuple[float, float]:
    """Return (min, max) — tuple is fine for simple 2-value return."""
    return min(numbers), max(numbers)


# ---------------------------------------------------------------------------
# 7. collections module — specialised containers
# ---------------------------------------------------------------------------

# Counter — count occurrences of elements (like a frequency dict)
# JS: no built-in; must manually reduce to {key: count}
text = "hello world"
char_counts = Counter(text)
print(char_counts.most_common(3))  # [('l', 3), ('o', 2), ('h', 1)]

word_counts = Counter("the quick brown fox the fox".split())
print(word_counts["the"])  # 2
print(word_counts["zoo"])  # 0 — Counter returns 0 for missing keys

# defaultdict — like dict but returns a default value for missing keys
# JS: no built-in; use obj[key] ?? [] then assign
graph: defaultdict[str, list[str]] = defaultdict(list)
graph["a"].append("b")  # no KeyError — creates [] on first access
graph["a"].append("c")
graph["b"].append("d")

# Group items without setdefault boilerplate
words_list = ["apple", "art", "banana", "brick", "cherry"]
by_first_letter: defaultdict[str, list[str]] = defaultdict(list)
for word in words_list:
    by_first_letter[word[0]].append(word)

# deque — double-ended queue with O(1) appends/pops on BOTH ends
# list.pop(0) is O(n); deque.popleft() is O(1)
queue: deque[str] = deque()
queue.append("first")  # add to right (end)
queue.append("second")
queue.appendleft("zero")  # add to left (front)
front = queue.popleft()  # O(1) remove from front — like JS queue

# Bounded deque — automatically discards oldest when full (e.g., rolling window)
recent_log: deque[str] = deque(maxlen=3)
for msg in ["a", "b", "c", "d", "e"]:
    recent_log.append(msg)
print(list(recent_log))  # ['c', 'd', 'e'] — only last 3

# ---------------------------------------------------------------------------
# 8. Slicing — lst[start:stop:step]
# ---------------------------------------------------------------------------
# JS: .slice(start, end) — no step parameter; no negative step trick

data: list[int] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

print(data[2:5])  # [2, 3, 4]  — same as JS .slice(2, 5)
print(data[:3])  # [0, 1, 2]  — from start
print(data[7:])  # [7, 8, 9]  — to end
print(data[-3:])  # [7, 8, 9]  — last 3
print(data[::2])  # [0, 2, 4, 6, 8]  — every other
print(data[1::2])  # [1, 3, 5, 7, 9]  — odd indices
print(data[::-1])  # [9,8,...,0] — reverse! (JS: .reverse() mutates)

# String slicing — same syntax
s = "Hello, World!"
print(s[7:12])  # "World"
print(s[::-1])  # "!dlroW ,olleH"

# ---------------------------------------------------------------------------
# 9. Unpacking — extended and starred
# ---------------------------------------------------------------------------
# JS: const [first, ...rest] = arr;  (destructuring — similar)

first, *rest = [1, 2, 3, 4, 5]
head, *middle, last = [1, 2, 3, 4, 5]

# Swap without temp (Python idiom)
a, b = 1, 2
a, b = b, a

# Unpack in for loop
pairs: list[tuple[str, int]] = [("alice", 95), ("bob", 87)]
for name, score in pairs:
    print(f"{name}: {score}")


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

def exercise_1_word_count(text: str) -> dict[str, int]:
    """
    Count occurrences of each word in text (case-insensitive).
    Split on whitespace, ignore punctuation by stripping non-alpha chars.

    Examples:
        exercise_1_word_count("the cat sat on the mat") ->
            {"the": 2, "cat": 1, "sat": 1, "on": 1, "mat": 1}
        exercise_1_word_count("") -> {}
    """
    # TODO: Exercise 1 — implement word count

    return dict(Counter(text.lower().split()))


def exercise_2_unique_sorted(items: list[int]) -> list[int]:
    """
    Return a sorted list of unique items.

    Examples:
        exercise_2_unique_sorted([3, 1, 4, 1, 5, 9, 2, 6, 5]) -> [1, 2, 3, 4, 5, 6, 9]
        exercise_2_unique_sorted([]) -> []
        exercise_2_unique_sorted([1, 1, 1]) -> [1]
    """
    # TODO: Exercise 2 — implement unique sorted

    return sorted(set(items))


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Chapter 03: Data Structures")
    print("=" * 60)

    print("\n--- list operations ---")
    lst: list[int] = [3, 1, 4, 1, 5]
    lst.append(9)
    lst.sort()
    print(lst)

    print("\n--- tuple as key ---")
    cache: dict[tuple[int, int], str] = {(0, 0): "origin"}
    print(cache[(0, 0)])

    print("\n--- dict ---")
    d = {"a": 1, "b": 2}
    d |= {"b": 99, "c": 3}
    print(d)

    print("\n--- set operations ---")
    print(primes | evens)
    print(primes & evens)

    print("\n--- Counter ---")
    c = Counter("abracadabra")
    print(c.most_common(3))

    print("\n--- defaultdict ---")
    print(dict(by_first_letter))

    print("\n--- deque rolling window ---")
    print(list(recent_log))

    print("\n--- slicing ---")
    print(data[::-1])

    print("\n--- NamedTuple ---")
    print(v, v._asdict())

    print("\nRun tests: uv run pytest tests/test_ch03.py")

    print(exercise_1_word_count("the cat sat on the mat"))
    print(exercise_2_unique_sorted([3, 1, 4, 1, 5, 9, 2, 6, 5]))

    sys.exit(0)
