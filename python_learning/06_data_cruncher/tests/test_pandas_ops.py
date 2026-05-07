"""Tests for pandas_ops module."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from data_cruncher.pandas_ops import (
    aggregate_by_group,
    clean_dataframe,
    load_csv_with_types,
    top_n_by_group,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "group": ["A", "A", "B", "B", "A", "B"],
            "value": [10, 20, 15, 25, 30, 5],
            "name": ["x", "y", "a", "b", "z", "c"],
        }
    )


@pytest.fixture
def dirty_df() -> pd.DataFrame:
    """DataFrame with NaN values for cleaning tests."""
    return pd.DataFrame(
        {
            "num": [1.0, np.nan, 3.0, np.nan],
            "label": ["a", None, "c", None],
        }
    )


@pytest.fixture
def all_nan_df() -> pd.DataFrame:
    """DataFrame containing one fully-NaN row."""
    return pd.DataFrame(
        {
            "num": [1.0, np.nan, 3.0],
            "label": ["a", np.nan, "c"],
        }
    )


# ---------------------------------------------------------------------------
# load_csv_with_types
# ---------------------------------------------------------------------------


def test_load_csv_basic(tmp_path: Path) -> None:
    csv = tmp_path / "data.csv"
    csv.write_text("a,b\n1,2\n3,4\n")
    df = load_csv_with_types(csv)
    assert list(df.columns) == ["a", "b"]
    assert len(df) == 2


def test_load_csv_with_date_column(tmp_path: Path) -> None:
    csv = tmp_path / "events.csv"
    csv.write_text("date,value\n2024-01-01,10\n2024-01-02,20\n")
    df = load_csv_with_types(csv, date_cols=["date"])
    assert pd.api.types.is_datetime64_any_dtype(df["date"])


def test_load_csv_no_date_cols(tmp_path: Path) -> None:
    csv = tmp_path / "plain.csv"
    csv.write_text("x,y\n1,2\n")
    df = load_csv_with_types(csv, date_cols=None)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1


# ---------------------------------------------------------------------------
# clean_dataframe
# ---------------------------------------------------------------------------


def test_clean_fills_numeric_nan(dirty_df: pd.DataFrame) -> None:
    result = clean_dataframe(dirty_df)
    assert result["num"].isna().sum() == 0


def test_clean_fills_numeric_with_median(dirty_df: pd.DataFrame) -> None:
    result = clean_dataframe(dirty_df)
    # Original non-NaN values: 1.0, 3.0 → median = 2.0
    assert result["num"].iloc[1] == pytest.approx(2.0)


def test_clean_fills_string_nan(dirty_df: pd.DataFrame) -> None:
    result = clean_dataframe(dirty_df)
    assert result["label"].isna().sum() == 0
    assert result["label"].iloc[1] == "unknown"


def test_clean_drops_all_nan_rows(all_nan_df: pd.DataFrame) -> None:
    """Row where every value is NaN should be removed."""
    df_with_full_nan = all_nan_df.copy()
    df_with_full_nan.iloc[1] = np.nan  # make row 1 fully NaN
    result = clean_dataframe(df_with_full_nan)
    assert len(result) == 2


def test_clean_does_not_mutate_original(dirty_df: pd.DataFrame) -> None:
    original_nans = dirty_df["num"].isna().sum()
    clean_dataframe(dirty_df)
    assert dirty_df["num"].isna().sum() == original_nans


# ---------------------------------------------------------------------------
# aggregate_by_group
# ---------------------------------------------------------------------------


def test_aggregate_columns(sample_df: pd.DataFrame) -> None:
    result = aggregate_by_group(sample_df, "group", "value")
    assert set(result.columns) == {"group", "mean", "std", "count"}


def test_aggregate_group_a_mean(sample_df: pd.DataFrame) -> None:
    result = aggregate_by_group(sample_df, "group", "value")
    a_row = result[result["group"] == "A"].iloc[0]
    # A values: 10, 20, 30 → mean = 20
    assert a_row["mean"] == pytest.approx(20.0)


def test_aggregate_group_b_count(sample_df: pd.DataFrame) -> None:
    result = aggregate_by_group(sample_df, "group", "value")
    b_row = result[result["group"] == "B"].iloc[0]
    assert b_row["count"] == 3


# ---------------------------------------------------------------------------
# top_n_by_group
# ---------------------------------------------------------------------------


def test_top_n_returns_correct_count(sample_df: pd.DataFrame) -> None:
    result = top_n_by_group(sample_df, "group", "value", n=2)
    # 2 groups × 2 rows each
    assert len(result) == 4


def test_top_n_group_a_values(sample_df: pd.DataFrame) -> None:
    result = top_n_by_group(sample_df, "group", "value", n=2)
    a_vals = sorted(result[result["group"] == "A"]["value"].tolist(), reverse=True)
    # A values sorted desc: 30, 20, 10 → top 2 are [30, 20]
    assert a_vals == [30, 20]


def test_top_n_default_is_three(sample_df: pd.DataFrame) -> None:
    result = top_n_by_group(sample_df, "group", "value")
    # Both groups have exactly 3 rows → all rows returned
    assert len(result) == len(sample_df)
