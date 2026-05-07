"""Pandas DataFrame operations for data analysis."""
import numpy as np
import pandas as pd
from pathlib import Path

from pandas import DataFrame


def load_csv_with_types(
        path: Path, date_cols: list[str] | None = None
) -> pd.DataFrame:
    """
    Load CSV, parse date columns if provided.

    Args:
        path: Path to the CSV file.
        date_cols: Column names to parse as datetime, or None.

    Returns:
        Loaded DataFrame with parsed date columns.
    """

    return DataFrame(pd.read_csv(path, parse_dates=date_cols if date_cols else False))


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean a DataFrame.

    Steps:
    1. Drop rows where ALL values are NaN.
    2. Fill remaining NaN in numeric columns with the column median.
    3. Fill remaining NaN in string/object columns with 'unknown'.

    Args:
        df: Input DataFrame (not modified in-place).

    Returns:
        Cleaned copy of the DataFrame.
    """

    df = df.copy()

    numeric_cols = df.select_dtypes(include="number").columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median())

    obj_cols = df.select_dtypes(include=["object", "string"]).columns
    df[obj_cols] = df[obj_cols].fillna("unknown")

    df = df.dropna(how="all")

    return df


def aggregate_by_group(
        df: pd.DataFrame, group_col: str, value_col: str
) -> pd.DataFrame:
    """
    Group by group_col and compute mean, std, count of value_col.

    Args:
        df: Input DataFrame.
        group_col: Column to group by.
        value_col: Numeric column to aggregate.

    Returns:
        DataFrame with columns: group_col, mean, std, count.
    """

    return df.groupby(group_col)[value_col].agg(mean="mean", std="std", count="count").reset_index()


def top_n_by_group(
        df: pd.DataFrame, group_col: str, value_col: str, n: int = 3
) -> pd.DataFrame:
    """
    Return top N rows per group by value_col (descending).

    Args:
        df: Input DataFrame.
        group_col: Column to group by.
        value_col: Column to sort by within each group.
        n: Number of top rows to keep per group.

    Returns:
        DataFrame with top N rows per group, sorted descending by value_col.
    """

    return (df
            .sort_values(value_col, ascending=False)
            .groupby(group_col, group_keys=False)
            .head(n)
            .reset_index(drop=True))
