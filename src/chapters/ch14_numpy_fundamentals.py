"""
Chapter 14: numpy Fundamentals
==============================
numpy is the foundation of scientific Python. It provides an n-dimensional array
(ndarray) with C-speed operations, enabling "vectorised" code that avoids slow
Python loops for numeric work.

There is NO direct JS equivalent -- the closest analogies are:
  - TypedArray (Float64Array etc.) -- same homogeneous-type idea, but 1D only,
    no broadcasting, no built-in math ops.
  - Libraries like ml5.js / onnxruntime-web wrap numpy-style tensors but hide them.

If you come from JS and are new to numpy, the mental shift is:
  "Instead of looping over elements, describe WHAT you want as an array operation
   and let numpy do the loop in compiled C code."
"""

from __future__ import annotations

import time

try:
    import numpy as np
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "numpy is required for Chapter 14.\n"
        "Install it with:  uv add numpy  or  pip install numpy"
    ) from exc


# ---------------------------------------------------------------------------
# 1. ndarray vs Python list
# ---------------------------------------------------------------------------
# Python list: heterogeneous (any type), elements are Python objects in heap memory.
# numpy ndarray: homogeneous (single dtype), stored in a contiguous C array.
# The contiguous layout allows SIMD and cache-friendly operations -- much faster.

def compare_list_vs_ndarray() -> None:
    """Show the structural difference between list and ndarray."""
    py_list = [1, 2, 3, 4, 5]
    arr = np.array([1, 2, 3, 4, 5])

    # Same content, very different objects
    print(f"list type: {type(py_list)}")  # <class 'list'>
    print(f"ndarray type: {type(arr)}")  # <class 'numpy.ndarray'>
    print(f"ndarray dtype: {arr.dtype}")  # int64 (platform-dependent)
    print(f"ndarray itemsize: {arr.itemsize}")  # bytes per element


# ---------------------------------------------------------------------------
# 2. Creating arrays
# ---------------------------------------------------------------------------

def create_arrays() -> None:
    """Demonstrate the most common array creation functions."""
    # From Python list
    a = np.array([1.0, 2.0, 3.0])  # inferred dtype: float64
    print("from list:", a)

    # Zeros and ones -- allocate without initialising to specific values
    zeros = np.zeros((3, 4))  # 3x4 matrix of 0.0
    ones = np.ones((2, 3), dtype=np.int32)  # 2x3 matrix of 1 (int32)
    print("zeros shape:", zeros.shape)
    print("ones dtype:", ones.dtype)

    # Range-like arrays
    r = np.arange(0, 10, 2)  # [0, 2, 4, 6, 8] -- like range()
    lin = np.linspace(0, 1, 5)  # [0.0, 0.25, 0.5, 0.75, 1.0]
    print("arange:", r)
    print("linspace:", lin)

    # Random arrays
    rng = np.random.default_rng(seed=42)  # reproducible random generator
    rand = rng.random((2, 3))  # uniform [0, 1) floats
    print("random:\n", rand)


# ---------------------------------------------------------------------------
# 3. dtype -- data type matters
# ---------------------------------------------------------------------------
# dtype controls memory per element AND the range / precision of values.
# Choosing the right dtype can cut memory use by 4-8x for large datasets.

DTYPE_EXAMPLES: dict[str, np.dtype] = {  # type: ignore[type-arg]
    "int32": np.dtype(np.int32),  # 4 bytes, range -2^31 .. 2^31-1
    "int64": np.dtype(np.int64),  # 8 bytes, default integer on 64-bit systems
    "float32": np.dtype(np.float32),  # 4 bytes, ~7 significant decimal digits
    "float64": np.dtype(np.float64),  # 8 bytes, ~15 significant decimal digits (default)
    "bool": np.dtype(np.bool_),  # 1 byte, True/False
}


def dtype_memory_demo() -> None:
    """Show memory footprint difference between dtypes."""
    n = 1_000_000
    a_f64 = np.ones(n, dtype=np.float64)
    a_f32 = np.ones(n, dtype=np.float32)
    print(f"float64 nbytes: {a_f64.nbytes:,}")  # 8_000_000
    print(f"float32 nbytes: {a_f32.nbytes:,}")  # 4_000_000 -- half the memory


# ---------------------------------------------------------------------------
# 4. Shape and reshape
# ---------------------------------------------------------------------------

def shape_operations() -> None:
    """Demonstrate shape, reshape, and flatten."""
    a = np.arange(12)  # 1D array with 12 elements
    print("shape:", a.shape)  # (12,)
    print("ndim:", a.ndim)  # 1
    print("size:", a.size)  # 12

    matrix = a.reshape(3, 4)  # reinterpret as 3 rows x 4 columns (no copy)
    print("reshaped:\n", matrix)
    print("matrix shape:", matrix.shape)  # (3, 4)
    print("matrix ndim:", matrix.ndim)  # 2

    flat = matrix.flatten()  # always returns a COPY as 1D array
    print("flattened:", flat)

    # reshape(-1, ...) lets numpy infer the missing dimension
    col = a.reshape(-1, 1)  # (12, 1) -- column vector
    print("column vector shape:", col.shape)


# ---------------------------------------------------------------------------
# 5. Indexing and slicing
# ---------------------------------------------------------------------------

def demonstrate_indexing() -> None:
    """Show 1D and 2D indexing, including negative indices."""
    a = np.array([10, 20, 30, 40, 50])

    # 1D -- same syntax as Python lists
    print(a[0])  # 10
    print(a[-1])  # 50
    print(a[1:4])  # [20, 30, 40]
    print(a[::2])  # [10, 30, 50]  -- every other element

    # 2D -- comma syntax: a[row, col]
    m = np.arange(9).reshape(3, 3)
    # [[0, 1, 2],
    #  [3, 4, 5],
    #  [6, 7, 8]]

    print(m[0, 1])  # 1  -- row 0, col 1
    print(m[:, 1])  # [1, 4, 7] -- all rows, column 1
    print(m[1, :])  # [3, 4, 5] -- row 1, all columns
    print(m[0:2, 1:3])  # sub-matrix rows 0-1, cols 1-2


# ---------------------------------------------------------------------------
# 6. Boolean indexing -- very powerful, no JS equivalent
# ---------------------------------------------------------------------------
# Boolean indexing uses a boolean array as a mask to select elements.
# In JS you would do arr.filter(x => x > 5); numpy does it without a callback.

def demonstrate_boolean_indexing() -> None:
    """Show boolean mask selection and assignment."""
    a = np.array([3, 7, 1, 9, 4, 6])

    mask = a > 5  # array([False, True, False, True, False, True])
    big = a[mask]  # array([7, 9, 6])
    print("elements > 5:", big)

    # Compound conditions -- use & (and) | (or) -- NOT Python 'and'/'or'
    between = a[(a >= 3) & (a <= 6)]
    print("between 3 and 6:", between)

    # In-place modification using mask
    b = a.copy()
    b[b > 5] = 0  # zero out elements greater than 5
    print("zeroed out:", b)  # [3, 0, 1, 0, 4, 0]


# ---------------------------------------------------------------------------
# 7. Vectorized operations -- no loops needed
# ---------------------------------------------------------------------------
# JS: you loop or use .map(). numpy: express the operation on the whole array.
# The loop happens inside C code -- 10-100x faster for large arrays.

def demonstrate_vectorized_ops() -> None:
    """Show element-wise arithmetic and ufuncs."""
    a = np.array([1.0, 4.0, 9.0, 16.0])
    b = np.array([2.0, 2.0, 3.0, 4.0])

    print("a + b:", a + b)  # element-wise add
    print("a * 2:", a * 2)  # scalar broadcast
    print("a / b:", a / b)  # element-wise divide
    print("sqrt(a):", np.sqrt(a))  # universal function (ufunc) -- sqrt each element
    print("log(a):", np.log(a))  # natural log


# ---------------------------------------------------------------------------
# 8. Broadcasting -- operating on different shapes
# ---------------------------------------------------------------------------
# Broadcasting lets numpy apply operations between arrays of different shapes
# by virtually repeating the smaller array to match the larger one.
# This avoids explicit tiling -- memory is NOT actually duplicated.

def demonstrate_broadcasting() -> None:
    """Show broadcasting with a matrix + row vector."""
    matrix = np.ones((3, 4))  # shape (3, 4)
    row = np.array([1, 2, 3, 4])  # shape (4,)

    # numpy broadcasts row across all 3 rows of matrix
    # effectively: each row of matrix gets [1,2,3,4] added to it
    result = matrix + row  # shape (3, 4)
    print("broadcasted result:\n", result)

    # Column vector broadcasting
    col = np.array([[10], [20], [30]])  # shape (3, 1)
    result2 = matrix + col  # shape (3, 4)
    print("column broadcast:\n", result2)


# ---------------------------------------------------------------------------
# 9. Aggregation
# ---------------------------------------------------------------------------

def demonstrate_aggregation() -> None:
    """Show reduction functions across axes."""
    m = np.array([[1, 2, 3],
                  [4, 5, 6]])

    print("total sum:", np.sum(m))  # 21
    print("mean:", np.mean(m))  # 3.5
    print("max:", np.max(m))  # 6
    print("min:", np.min(m))  # 1
    print("std:", np.std(m))  # standard deviation
    print("argmax:", np.argmax(m))  # index of max in flattened array (5)

    # axis=0 collapses rows (operates down columns)
    print("sum axis=0:", np.sum(m, axis=0))  # [5, 7, 9]
    # axis=1 collapses columns (operates across rows)
    print("sum axis=1:", np.sum(m, axis=1))  # [6, 15]


# ---------------------------------------------------------------------------
# 10. Matrix operations
# ---------------------------------------------------------------------------

def demonstrate_matrix_ops() -> None:
    """Show matrix multiply, transpose, and dot product."""
    a = np.array([[1, 2],
                  [3, 4]])
    b = np.array([[5, 6],
                  [7, 8]])

    # @ is the matrix multiplication operator (Python 3.5+ / PEP 465)
    product = a @ b
    print("a @ b:\n", product)

    # Transpose -- swap rows and columns
    print("a.T:\n", a.T)

    # np.dot -- equivalent to @ for 2D arrays; also dot product for 1D vectors
    v1 = np.array([1, 2, 3])
    v2 = np.array([4, 5, 6])
    print("dot product:", np.dot(v1, v2))  # 1*4 + 2*5 + 3*6 = 32


# ---------------------------------------------------------------------------
# 11. np.where -- vectorized conditional
# ---------------------------------------------------------------------------
# np.where(condition, value_if_true, value_if_false)
# JS equivalent: array.map(x => condition(x) ? trueVal : falseVal)
# numpy does it without a Python-level loop.

def demonstrate_np_where() -> None:
    """Show np.where for element-wise conditional assignment."""
    a = np.array([-3, 1, -1, 4, -2, 6])

    # Replace negatives with 0 (ReLU activation function)
    relu = np.where(a > 0, a, 0)
    print("ReLU:", relu)  # [0, 1, 0, 4, 0, 6]

    # Replace with labels based on condition
    labels = np.where(a > 0, "positive", "non-positive")
    print("labels:", labels)


# ---------------------------------------------------------------------------
# 12. Stacking and splitting
# ---------------------------------------------------------------------------

def demonstrate_stack_split() -> None:
    """Show array concatenation and splitting."""
    a = np.array([1, 2, 3])
    b = np.array([4, 5, 6])

    # Stack along different axes
    h = np.hstack([a, b])  # horizontal: [1,2,3,4,5,6]
    v = np.vstack([a, b])  # vertical:  [[1,2,3],[4,5,6]]
    print("hstack:", h)
    print("vstack:\n", v)

    # Concatenate -- more general
    c = np.concatenate([a, b])  # same as hstack for 1D
    print("concatenate:", c)

    # Split into equal chunks
    parts = np.split(c, 3)  # 3 chunks of 2 elements each
    print("split:", parts)


# ---------------------------------------------------------------------------
# Performance comparison: pure Python loop vs numpy
# ---------------------------------------------------------------------------

def _python_loop_sum(n: int) -> float:
    """Sum squares using a pure Python loop."""
    total = 0.0
    for i in range(n):
        total += i * i
    return total


def _numpy_vectorized_sum(n: int) -> float:
    """Sum squares using numpy vectorized operation."""
    a = np.arange(n, dtype=np.float64)
    return float(np.sum(a * a))


def run_performance_comparison(n: int = 1_000_000) -> None:
    """Time Python loop vs numpy vectorized summation of squares."""
    # Warm up to avoid first-run overhead
    _python_loop_sum(100)
    _numpy_vectorized_sum(100)

    t0 = time.perf_counter()
    _python_loop_sum(n)
    python_time = time.perf_counter() - t0

    t0 = time.perf_counter()
    _numpy_vectorized_sum(n)
    numpy_time = time.perf_counter() - t0

    speedup = python_time / numpy_time if numpy_time > 0 else float("inf")
    print(f"Python loop:      {python_time:.4f}s")
    print(f"numpy vectorized: {numpy_time:.4f}s")
    print(f"Speedup: {speedup:.1f}x")


# ---------------------------------------------------------------------------
# Practical example: normalise array and find outliers
# ---------------------------------------------------------------------------

def normalize_and_find_outliers(
        data: np.ndarray,
        z_threshold: float = 2.0,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Normalise data to zero mean / unit std and return (normalised, outlier_indices).

    Outliers are elements whose |z-score| exceeds z_threshold.
    This is a common preprocessing step in ML pipelines.
    """
    mean = np.mean(data)
    std = np.std(data)
    normalised = (data - mean) / std  # broadcasting: scalar subtracted from array
    outlier_indices = np.where(np.abs(normalised) > z_threshold)[0]
    return normalised, outlier_indices


# ---------------------------------------------------------------------------
# Exercise 1
# ---------------------------------------------------------------------------
def exercise_1_normalize(arr: np.ndarray) -> np.ndarray:
    """
    Normalize array to the [0, 1] range using min-max normalization.

    Formula: (x - min) / (max - min)

    Edge case: if max == min (all values identical), return an array of zeros
    with the same shape.

    Args:
        arr: 1D or nD numpy array of floats.

    Returns:
        Array of same shape with values in [0, 1].
    """

    arr_min = arr.min()
    arr_max = arr.max()

    if arr_min == arr_max:
        return np.zeros_like(arr)

    return (arr - arr_min) / (arr_max - arr_min)


# ---------------------------------------------------------------------------
# Exercise 2
# ---------------------------------------------------------------------------
def exercise_2_moving_average(arr: np.ndarray, window: int) -> np.ndarray:
    """
    Compute a simple moving average using numpy (no Python loops).

    Each output element is the mean of 'window' consecutive input elements.

    Args:
        arr: 1D numpy array.
        window: Number of elements to average (must be >= 1 and <= len(arr)).

    Returns:
        1D array of length len(arr) - window + 1.

    Hint:
        np.cumsum combined with slicing avoids a loop.
        Alternatively, use np.convolve with np.ones(window) / window.
    """

    weights = np.ones(window) / window

    return np.convolve(arr, weights, mode='valid')


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("numpy performance comparison")
    print("=" * 60)
    run_performance_comparison()

    print("\n" + "=" * 60)
    print("Array creation samples")
    print("=" * 60)
    create_arrays()

    print("\n" + "=" * 60)
    print("Boolean indexing")
    print("=" * 60)
    demonstrate_boolean_indexing()
