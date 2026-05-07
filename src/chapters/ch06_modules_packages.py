"""
Chapter 06: Modules & Packages

Python's module system maps loosely to JS ESM but with important differences:
  - `import module` keeps namespace (like `import * as module from './module'`)
  - `from module import name` pulls in specific names (like `import { name } from './module'`)
  - Packages need __init__.py (or are namespace packages without it)
  - No tree-shaking — unused imports still execute module-level code
"""

import importlib
import importlib.util
import sys
from collections import Counter, OrderedDict, defaultdict, deque
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import Path

# ---------------------------------------------------------------------------
# __all__ — controls what `from module import *` exports
# ---------------------------------------------------------------------------
# JS: you control exports explicitly with `export`. Python uses __all__.
# If __all__ is not defined, `import *` exports all names without leading _.

__all__ = [
    "greet",
    "exercise_1_module_info",
    "exercise_2_lazy_import",
]


# ---------------------------------------------------------------------------
# 1. import styles
# ---------------------------------------------------------------------------
# import module           → access as module.name (preserves namespace)
# from module import name → direct access, but pollutes local namespace
#
# Prefer `import module` for standard library modules to avoid name clashes.
# Use `from module import name` when the name is unambiguous and used often.
#
# Examples (already imported at the top of this file):
#   import sys              → sys.path, sys.argv
#   from pathlib import Path → Path('/tmp')


# ---------------------------------------------------------------------------
# 2. __name__ == "__main__" guard
# ---------------------------------------------------------------------------
# When a file is run directly, __name__ == "__main__".
# When imported, __name__ is the module's dotted path.
# This lets a file be both a runnable script and an importable module.
# JS equivalent: requires explicit checks or separate entry points.

def greet(name: str) -> str:
    """Simple greeting — demonstrates importable function."""
    return f"Hello, {name}!"


# ---------------------------------------------------------------------------
# 3. sys.path — module search order
# ---------------------------------------------------------------------------

def show_module_search_path() -> list[str]:
    """Return the current module search path."""
    # Python searches sys.path in order:
    # 1. Script directory (or '' for interactive)
    # 2. PYTHONPATH environment variable entries
    # 3. Standard library directories
    # 4. site-packages (installed packages)
    return list(sys.path)


# ---------------------------------------------------------------------------
# 4. importlib — dynamic imports
# ---------------------------------------------------------------------------
# JS equivalent: import() dynamic import (async).
# Python's importlib.import_module is synchronous.

def dynamic_import(module_name: str) -> object:
    """Import a module by name at runtime."""
    return importlib.import_module(module_name)


def module_exists(module_name: str) -> bool:
    """Check if a module can be imported without actually importing it."""
    spec = importlib.util.find_spec(module_name)
    return spec is not None


# ---------------------------------------------------------------------------
# 5. Standard library overview
# ---------------------------------------------------------------------------
# Python's stdlib is large and covers many use cases without third-party libs.

def stdlib_showcase() -> dict[str, object]:
    """Demonstrate key stdlib modules."""
    results: dict[str, object] = {}

    # pathlib — modern file system paths (prefer over os.path)
    p = Path("/tmp") / "example" / "file.txt"
    results["pathlib_stem"] = p.stem  # 'file'
    results["pathlib_suffix"] = p.suffix  # '.txt'
    results["pathlib_parts"] = p.parts  # ('/tmp', 'example', 'file.txt')

    # datetime
    now = datetime.now()
    results["datetime_year"] = now.year
    results["timedelta_days"] = (now + timedelta(days=7)).day

    # collections
    c: Counter[str] = Counter("abracadabra")
    results["counter_most_common"] = c.most_common(2)  # [('a', 5), ('b', 2)]

    d: defaultdict[str, list[int]] = defaultdict(list)
    d["key"].append(1)
    d["key"].append(2)
    results["defaultdict_key"] = d["key"]  # [1, 2]

    dq: deque[int] = deque([1, 2, 3], maxlen=3)
    dq.appendleft(0)  # removes 3 from the right automatically
    results["deque_after_appendleft"] = list(dq)  # [0, 1, 2]

    # OrderedDict (Python 3.7+ dicts are ordered; OrderedDict has move_to_end)
    od: OrderedDict[str, int] = OrderedDict([("a", 1), ("b", 2)])
    od.move_to_end("a")
    results["ordered_dict_order"] = list(od.keys())  # ['b', 'a']

    return results


# ---------------------------------------------------------------------------
# 6. __slots__ — memory optimization for classes
# ---------------------------------------------------------------------------
# __slots__ prevents the creation of __dict__ on instances.
# Useful for classes instantiated thousands of times (data containers).

class Point:
    """A 2D point — uses __slots__ to reduce per-instance memory overhead."""

    __slots__ = ("x", "y")  # only these attributes are allowed

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def distance_to_origin(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def __repr__(self) -> str:
        return f"Point(x={self.x}, y={self.y})"


# ---------------------------------------------------------------------------
# 7. Circular import problem and how to avoid it
# ---------------------------------------------------------------------------
# Circular imports happen when A imports B and B imports A.
#
# Solutions (in order of preference):
#   1. Restructure code — move shared logic to a third module C
#   2. Defer the import to inside the function that needs it
#   3. Use TYPE_CHECKING guard for type annotations only
#
# Example of deferred import (safe pattern):

def get_json_encoder() -> Callable[..., str]:
    """Return json.dumps — import deferred to avoid hypothetical circular dep."""
    import json  # deferred import — safe even if called from a circular module
    return json.dumps


import importlib


# ---------------------------------------------------------------------------
# Exercises Solutions
# ---------------------------------------------------------------------------

def exercise_1_module_info(module_name: str) -> dict[str, object]:
    """
    Import the named stdlib module using importlib and return a dict with:
      - 'name': module.__name__
      - 'file': str(module.__file__) or None if it's a built-in
      - 'doc': first line of the module's docstring, or '' if no docstring
    """

    mod = importlib.import_module(module_name)

    file_attr = getattr(mod, '__file__', None)
    file_path = str(file_attr) if file_attr is not None else None

    doc_attr = getattr(mod, '__doc__', None)
    if doc_attr and doc_attr.strip():
        first_line_doc = doc_attr.strip().split('\n')[0].strip()
    else:
        first_line_doc = ''

    return {
        'name': mod.__name__,
        'file': file_path,
        'doc': first_line_doc
    }


_LAZY_MODULE_CACHE: dict[str, object] = {}


def exercise_2_lazy_import(module_name: str) -> object:
    """
    Return a module object for the given module_name.
    The module must be imported lazily — only imported the first time this
    function is called with a given name.
    """

    if module_name not in _LAZY_MODULE_CACHE:
        _LAZY_MODULE_CACHE[module_name] = importlib.import_module(module_name)

    return _LAZY_MODULE_CACHE[module_name]


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=== Chapter 06: Modules & Packages ===\n")

    print(f"1. greet(): {greet('Python')}\n")

    print("2. module_exists():")
    for mod in ["json", "os", "nonexistent_module_xyz"]:
        print(f"   {mod}: {module_exists(mod)}")
    print()

    print("3. stdlib_showcase (selected):")
    showcase = stdlib_showcase()
    for key in ["pathlib_stem", "pathlib_suffix", "counter_most_common", "deque_after_appendleft"]:
        print(f"   {key}: {showcase[key]}")
    print()

    print("4. __slots__ Point:")
    p = Point(3.0, 4.0)
    print(f"   {p} -> distance={p.distance_to_origin()}")
    try:
        p.z = 0.0  # type: ignore[attr-defined]  # __slots__ prevents this
    except AttributeError as e:
        print(f"   Cannot add .z: {e}")
    print()

    print("5. sys.path (first 3 entries):")
    for entry in show_module_search_path()[:3]:
        print(f"   {entry}")
    print()

    print("Done.")
