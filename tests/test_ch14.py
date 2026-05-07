"""Tests for Chapter 14: numpy Fundamentals."""

from __future__ import annotations

import pytest

try:
    import numpy as np
    from numpy.testing import assert_array_almost_equal, assert_array_equal
except ImportError:
    pytest.skip("numpy not installed", allow_module_level=True)

from chapters.ch14_numpy_fundamentals import (
    demonstrate_boolean_indexing,
    demonstrate_broadcasting,
    demonstrate_indexing,
    normalize_and_find_outliers,
    exercise_1_normalize,
    exercise_2_moving_average,
)


# ---------------------------------------------------------------------------
# Array creation
# ---------------------------------------------------------------------------

class TestArrayCreation:
    def test_array_from_list(self) -> None:
        a = np.array([1, 2, 3])
        assert a.shape == (3,)
        assert a.ndim == 1
        assert a.size == 3

    def test_zeros_shape(self) -> None:
        z = np.zeros((3, 4))
        assert z.shape == (3, 4)
        assert np.all(z == 0)

    def test_ones_dtype(self) -> None:
        o = np.ones((2, 3), dtype=np.int32)
        assert o.dtype == np.int32
        assert np.all(o == 1)

    def test_arange(self) -> None:
        r = np.arange(0, 10, 2)
        assert_array_equal(r, [0, 2, 4, 6, 8])

    def test_linspace(self) -> None:
        lin = np.linspace(0, 1, 5)
        assert len(lin) == 5
        assert lin[0] == pytest.approx(0.0)
        assert lin[-1] == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# Shape and reshape
# ---------------------------------------------------------------------------

class TestShapeReshape:
    def test_reshape_changes_shape(self) -> None:
        a = np.arange(12)
        m = a.reshape(3, 4)
        assert m.shape == (3, 4)
        assert m.ndim == 2

    def test_reshape_total_elements_preserved(self) -> None:
        a = np.arange(12)
        m = a.reshape(3, 4)
        assert m.size == a.size

    def test_flatten_returns_1d(self) -> None:
        m = np.arange(6).reshape(2, 3)
        flat = m.flatten()
        assert flat.ndim == 1
        assert flat.size == 6

    def test_reshape_infer_dimension(self) -> None:
        a = np.arange(12)
        col = a.reshape(-1, 1)
        assert col.shape == (12, 1)


# ---------------------------------------------------------------------------
# Indexing and slicing
# ---------------------------------------------------------------------------

class TestIndexingSlicing:
    def test_1d_index(self) -> None:
        a = np.array([10, 20, 30, 40, 50])
        assert a[0] == 10
        assert a[-1] == 50

    def test_1d_slice(self) -> None:
        a = np.array([10, 20, 30, 40, 50])
        assert_array_equal(a[1:4], [20, 30, 40])

    def test_2d_element(self) -> None:
        m = np.arange(9).reshape(3, 3)
        assert m[0, 1] == 1
        assert m[2, 2] == 8

    def test_2d_column_slice(self) -> None:
        m = np.arange(9).reshape(3, 3)
        assert_array_equal(m[:, 1], [1, 4, 7])

    def test_2d_row_slice(self) -> None:
        m = np.arange(9).reshape(3, 3)
        assert_array_equal(m[1, :], [3, 4, 5])


# ---------------------------------------------------------------------------
# Boolean indexing
# ---------------------------------------------------------------------------

class TestBooleanIndexing:
    def test_select_greater_than(self) -> None:
        a = np.array([3, 7, 1, 9, 4, 6])
        result = a[a > 5]
        assert_array_equal(result, [7, 9, 6])

    def test_compound_condition(self) -> None:
        a = np.array([1, 3, 5, 7, 9])
        result = a[(a >= 3) & (a <= 7)]
        assert_array_equal(result, [3, 5, 7])

    def test_in_place_assignment(self) -> None:
        a = np.array([3, 7, 1, 9, 4, 6])
        b = a.copy()
        b[b > 5] = 0
        assert_array_equal(b, [3, 0, 1, 0, 4, 0])


# ---------------------------------------------------------------------------
# Vectorized operations and broadcasting
# ---------------------------------------------------------------------------

class TestVectorizedOps:
    def test_elementwise_add(self) -> None:
        a = np.array([1.0, 2.0, 3.0])
        b = np.array([4.0, 5.0, 6.0])
        assert_array_equal(a + b, [5.0, 7.0, 9.0])

    def test_scalar_multiply(self) -> None:
        a = np.array([1, 2, 3])
        assert_array_equal(a * 3, [3, 6, 9])

    def test_sqrt_ufunc(self) -> None:
        a = np.array([1.0, 4.0, 9.0, 16.0])
        assert_array_almost_equal(np.sqrt(a), [1.0, 2.0, 3.0, 4.0])

    def test_broadcasting_row_vector(self) -> None:
        matrix = np.ones((3, 4))
        row = np.array([1, 2, 3, 4])
        result = matrix + row
        assert result.shape == (3, 4)
        assert_array_equal(result[0], [2, 3, 4, 5])
        assert_array_equal(result[2], [2, 3, 4, 5])

    def test_np_where(self) -> None:
        a = np.array([-3, 1, -1, 4, -2, 6])
        relu = np.where(a > 0, a, 0)
        assert_array_equal(relu, [0, 1, 0, 4, 0, 6])


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------

class TestAggregation:
    def test_sum(self) -> None:
        a = np.array([1, 2, 3, 4, 5])
        assert np.sum(a) == 15

    def test_mean(self) -> None:
        a = np.array([2.0, 4.0, 6.0])
        assert np.mean(a) == pytest.approx(4.0)

    def test_argmax(self) -> None:
        a = np.array([1, 5, 3, 9, 2])
        assert np.argmax(a) == 3

    def test_axis_sum(self) -> None:
        m = np.array([[1, 2, 3], [4, 5, 6]])
        assert_array_equal(np.sum(m, axis=0), [5, 7, 9])
        assert_array_equal(np.sum(m, axis=1), [6, 15])


# ---------------------------------------------------------------------------
# Matrix operations
# ---------------------------------------------------------------------------

class TestMatrixOps:
    def test_matmul(self) -> None:
        a = np.array([[1, 2], [3, 4]])
        b = np.array([[5, 6], [7, 8]])
        result = a @ b
        expected = np.array([[19, 22], [43, 50]])
        assert_array_equal(result, expected)

    def test_transpose(self) -> None:
        a = np.array([[1, 2, 3], [4, 5, 6]])
        assert a.T.shape == (3, 2)
        assert a.T[0, 1] == 4

    def test_dot_product(self) -> None:
        v1 = np.array([1, 2, 3])
        v2 = np.array([4, 5, 6])
        assert np.dot(v1, v2) == 32


# ---------------------------------------------------------------------------
# normalize_and_find_outliers
# ---------------------------------------------------------------------------

class TestNormalizeAndFindOutliers:
    def test_normalised_mean_zero(self) -> None:
        a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        normed, _ = normalize_and_find_outliers(a)
        assert np.mean(normed) == pytest.approx(0.0, abs=1e-10)

    def test_normalised_std_one(self) -> None:
        a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        normed, _ = normalize_and_find_outliers(a)
        assert np.std(normed) == pytest.approx(1.0, abs=1e-10)

    def test_outlier_detection(self) -> None:
        # Array where the last element is a clear outlier
        a = np.array([1.0, 1.1, 0.9, 1.0, 1.05, 100.0])
        _, outliers = normalize_and_find_outliers(a, z_threshold=2.0)
        assert 5 in outliers  # index 5 is the outlier


# ---------------------------------------------------------------------------
# Exercise 1: min-max normalization
# ---------------------------------------------------------------------------

class TestExercise1Normalize:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            exercise_1_normalize(np.array([1.0, 2.0, 3.0]))

    @pytest.mark.skip(reason="implement exercise first")
    def test_min_is_zero(self) -> None:
        a = np.array([1.0, 3.0, 5.0, 7.0, 9.0])
        result = exercise_1_normalize(a)
        assert result.min() == pytest.approx(0.0)

    @pytest.mark.skip(reason="implement exercise first")
    def test_max_is_one(self) -> None:
        a = np.array([1.0, 3.0, 5.0, 7.0, 9.0])
        result = exercise_1_normalize(a)
        assert result.max() == pytest.approx(1.0)

    @pytest.mark.skip(reason="implement exercise first")
    def test_values_in_range(self) -> None:
        rng = np.random.default_rng(0)
        a = rng.random(100) * 50 - 25  # values in [-25, 25]
        result = exercise_1_normalize(a)
        assert result.min() >= 0.0
        assert result.max() <= 1.0 + 1e-10

    @pytest.mark.skip(reason="implement exercise first")
    def test_specific_values(self) -> None:
        a = np.array([0.0, 5.0, 10.0])
        result = exercise_1_normalize(a)
        assert_array_almost_equal(result, [0.0, 0.5, 1.0])

    @pytest.mark.skip(reason="implement exercise first")
    def test_constant_array_returns_zeros(self) -> None:
        a = np.array([3.0, 3.0, 3.0])
        result = exercise_1_normalize(a)
        assert_array_equal(result, [0.0, 0.0, 0.0])


# ---------------------------------------------------------------------------
# Exercise 2: moving average
# ---------------------------------------------------------------------------

class TestExercise2MovingAverage:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            exercise_2_moving_average(np.array([1.0, 2.0, 3.0]), window=2)

    @pytest.mark.skip(reason="implement exercise first")
    def test_output_length(self) -> None:
        a = np.arange(10, dtype=float)
        result = exercise_2_moving_average(a, window=3)
        assert len(result) == 10 - 3 + 1  # 8

    @pytest.mark.skip(reason="implement exercise first")
    def test_window_1_returns_same(self) -> None:
        a = np.array([1.0, 2.0, 3.0, 4.0])
        result = exercise_2_moving_average(a, window=1)
        assert_array_almost_equal(result, a)

    @pytest.mark.skip(reason="implement exercise first")
    def test_specific_values(self) -> None:
        a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        result = exercise_2_moving_average(a, window=3)
        # Averages: [1+2+3]/3=2, [2+3+4]/3=3, [3+4+5]/3=4
        assert_array_almost_equal(result, [2.0, 3.0, 4.0])

    @pytest.mark.skip(reason="implement exercise first")
    def test_full_window_returns_single_element(self) -> None:
        a = np.array([1.0, 2.0, 3.0])
        result = exercise_2_moving_average(a, window=3)
        assert len(result) == 1
        assert result[0] == pytest.approx(2.0)
