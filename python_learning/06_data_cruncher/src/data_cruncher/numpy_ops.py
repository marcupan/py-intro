"""Numpy array operations for data analysis."""
import numpy as np


def compute_statistics(arr: np.ndarray) -> dict[str, float]:
    """
    Return dict with mean, std, min, max, median.

    Args:
        arr: 1-D numeric numpy array.

    Returns:
        Dictionary with keys: mean, std, min, max, median.
    """

    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr)),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
        "median": float(np.median(arr)),
    }


def normalize_minmax(arr: np.ndarray) -> np.ndarray:
    """
    Normalize array to [0, 1] using (x - min) / (max - min).

    Args:
        arr: 1-D numeric numpy array.

    Returns:
        Array of same shape with values in [0, 1].
    """

    arr_min = arr.min()
    arr_max = arr.max()

    if arr_max == arr_min:
        return np.zeros_like(arr, dtype=float)

    return (arr - arr_min) / (arr_max - arr_min)


def find_outliers(arr: np.ndarray, z_threshold: float = 2.0) -> np.ndarray:
    """
    Return boolean mask where True means the element is an outlier.

    Outlier: |z-score| > z_threshold where z = (x - mean) / std.

    Args:
        arr: 1-D numeric numpy array.
        z_threshold: z-score cutoff (default 2.0).

    Returns:
        Boolean ndarray of same shape as arr.
    """

    mean = arr.mean()
    std = arr.std()

    if std == 0:
        return np.zeros(len(arr), dtype=bool)

    z_scores = (arr - mean) / std

    return np.abs(z_scores) > z_threshold


def rolling_window(arr: np.ndarray, window: int) -> np.ndarray:
    """
    Compute rolling mean with given window size.

    Returns array of length len(arr) - window + 1.

    Args:
        arr: 1-D numeric numpy array.
        window: number of elements per window (must be >= 1).

    Returns:
        1-D array of rolling means.
    """

    # return np.array([arr[i:i + window].mean() for i in range(len(arr) - window + 1)])

    shape = (arr.size - window + 1, window)
    strides = (arr.strides[0], arr.strides[0])

    windows = np.lib.stride_tricks.as_strided(arr, shape, strides)

    return windows.mean(axis=1)


def correlation_matrix(data: np.ndarray) -> np.ndarray:
    """
    Compute correlation matrix for 2D array (rows=samples, cols=features).

    Args:
        data: 2-D array of shape (n_samples, n_features).

    Returns:
        Correlation matrix of shape (n_features, n_features).
    """

    return np.corrcoef(data.T)
