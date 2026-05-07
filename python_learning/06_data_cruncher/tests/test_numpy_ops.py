"""Tests for numpy_ops module."""
import numpy as np
import pytest

from data_cruncher.numpy_ops import (
    compute_statistics,
    correlation_matrix,
    find_outliers,
    normalize_minmax,
    rolling_window,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def simple_arr() -> np.ndarray:
    """Small integer array for basic tests."""
    return np.array([1.0, 2.0, 3.0, 4.0, 5.0])


@pytest.fixture
def uniform_arr() -> np.ndarray:
    """Array where all values are equal (edge case)."""
    return np.array([7.0, 7.0, 7.0, 7.0])


@pytest.fixture
def arr_with_outliers() -> np.ndarray:
    """Array with a clear outlier at the end."""
    return np.array([1.0, 2.0, 1.5, 2.0, 1.0, 100.0])


@pytest.fixture
def two_feature_data() -> np.ndarray:
    """2-D array (6 samples × 2 features) for correlation tests."""
    rng = np.random.default_rng(42)
    x = rng.standard_normal(6)
    # Second feature is perfectly correlated with first
    y = 2.0 * x + 1.0
    return np.column_stack([x, y])


# ---------------------------------------------------------------------------
# compute_statistics
# ---------------------------------------------------------------------------


def test_compute_statistics_keys(simple_arr: np.ndarray) -> None:
    result = compute_statistics(simple_arr)
    assert set(result.keys()) == {"mean", "std", "min", "max", "median"}


def test_compute_statistics_values(simple_arr: np.ndarray) -> None:
    result = compute_statistics(simple_arr)
    assert result["mean"] == pytest.approx(3.0)
    assert result["min"] == pytest.approx(1.0)
    assert result["max"] == pytest.approx(5.0)
    assert result["median"] == pytest.approx(3.0)


def test_compute_statistics_std(simple_arr: np.ndarray) -> None:
    result = compute_statistics(simple_arr)
    expected_std = float(np.std(simple_arr))
    assert result["std"] == pytest.approx(expected_std)


# ---------------------------------------------------------------------------
# normalize_minmax
# ---------------------------------------------------------------------------


def test_normalize_minmax_range(simple_arr: np.ndarray) -> None:
    result = normalize_minmax(simple_arr)
    assert float(result.min()) == pytest.approx(0.0)
    assert float(result.max()) == pytest.approx(1.0)


def test_normalize_minmax_values(simple_arr: np.ndarray) -> None:
    result = normalize_minmax(simple_arr)
    expected = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    np.testing.assert_allclose(result, expected)


def test_normalize_minmax_uniform_returns_zeros(uniform_arr: np.ndarray) -> None:
    """All-equal array should produce all zeros (no division by zero)."""
    result = normalize_minmax(uniform_arr)
    np.testing.assert_array_equal(result, np.zeros(len(uniform_arr)))


# ---------------------------------------------------------------------------
# find_outliers
# ---------------------------------------------------------------------------


def test_find_outliers_detects_extreme_value(arr_with_outliers: np.ndarray) -> None:
    mask = find_outliers(arr_with_outliers, z_threshold=2.0)
    # The last element (100.0) must be flagged as outlier
    assert mask[-1] is np.bool_(True)


def test_find_outliers_non_outliers_are_false(arr_with_outliers: np.ndarray) -> None:
    mask = find_outliers(arr_with_outliers, z_threshold=2.0)
    # All elements except the last should NOT be outliers
    assert not any(mask[:-1])


def test_find_outliers_returns_bool_array(simple_arr: np.ndarray) -> None:
    mask = find_outliers(simple_arr)
    assert mask.dtype == bool


def test_find_outliers_uniform_no_outliers(uniform_arr: np.ndarray) -> None:
    """Uniform array has std=0 — no outliers should be returned."""
    mask = find_outliers(uniform_arr)
    assert not any(mask)


# ---------------------------------------------------------------------------
# rolling_window
# ---------------------------------------------------------------------------


def test_rolling_window_output_length(simple_arr: np.ndarray) -> None:
    window = 3
    result = rolling_window(simple_arr, window)
    assert len(result) == len(simple_arr) - window + 1


def test_rolling_window_values() -> None:
    arr = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    result = rolling_window(arr, window=3)
    expected = np.array([2.0, 3.0, 4.0])  # (1+2+3)/3, (2+3+4)/3, (3+4+5)/3
    np.testing.assert_allclose(result, expected)


def test_rolling_window_size_one_returns_original(simple_arr: np.ndarray) -> None:
    result = rolling_window(simple_arr, window=1)
    np.testing.assert_array_equal(result, simple_arr)


# ---------------------------------------------------------------------------
# correlation_matrix
# ---------------------------------------------------------------------------


def test_correlation_matrix_shape(two_feature_data: np.ndarray) -> None:
    result = correlation_matrix(two_feature_data)
    assert result.shape == (2, 2)


def test_correlation_matrix_diagonal_ones(two_feature_data: np.ndarray) -> None:
    result = correlation_matrix(two_feature_data)
    np.testing.assert_allclose(np.diag(result), np.ones(2), atol=1e-10)


def test_correlation_matrix_perfect_correlation(two_feature_data: np.ndarray) -> None:
    """Features y = 2x + 1 are perfectly correlated — off-diagonal should be 1."""
    result = correlation_matrix(two_feature_data)
    assert result[0, 1] == pytest.approx(1.0, abs=1e-10)
    assert result[1, 0] == pytest.approx(1.0, abs=1e-10)
