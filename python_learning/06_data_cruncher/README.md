# 06 Data Cruncher

Hands-on introduction to **numpy** and **pandas** for a developer coming from JavaScript/TypeScript.

## What you will learn

| Concept | numpy | pandas |
|---|---|---|
| Descriptive statistics | `np.mean`, `np.std`, `np.median` | `df.describe()` |
| Normalisation | min-max scaling | — |
| Outlier detection | z-score with `np.abs` | — |
| Rolling aggregation | stride tricks / list comprehension | `df.rolling()` |
| Correlation | `np.corrcoef` | `df.corr()` |
| Loading data | — | `pd.read_csv` with `parse_dates` |
| Cleaning data | — | `dropna`, `fillna` |
| Grouping & aggregation | — | `groupby().agg()` |
| Top-N per group | — | `groupby().head()` |

## Project structure

```
06_data_cruncher/
├── pyproject.toml
├── README.md
├── src/
│   └── data_cruncher/
│       ├── __init__.py
│       ├── numpy_ops.py     ← implement the TODO blocks
│       └── pandas_ops.py    ← implement the TODO blocks
└── tests/
    ├── test_numpy_ops.py    ← complete — run to verify your code
    └── test_pandas_ops.py   ← complete — run to verify your code
```

## Getting started

```bash
# Install dependencies
uv sync --dev

# Run tests (all should fail until you fill in the TODOs)
uv run pytest

# Run with coverage report
uv run pytest --cov=data_cruncher --cov-report=term-missing
```

## JS → Python mapping

```js
// JS: array reduce for statistics
const mean = arr.reduce((a, b) => a + b, 0) / arr.length;
```

```python
# Python: numpy does it in one call
mean = np.mean(arr)          # scalar
stats = {
    "mean": np.mean(arr),
    "std":  np.std(arr),
}
```

```js
// JS: no built-in DataFrame — you'd use a library like arquero
```

```python
# Python: pandas DataFrame is the standard
df = pd.read_csv("data.csv")
df.groupby("category")["price"].agg(mean="mean", count="count")
```

## Key takeaways

- numpy arrays are *typed* and *fixed-size* — much faster than Python lists for numeric work.
- `np.corrcoef` treats rows as variables, so pass `data.T` for `(samples × features)` input.
- pandas `groupby().agg()` with named aggregations (`mean="mean"`) keeps column names readable.
- Always work on a **copy** inside cleaning functions (`df = df.copy()`) to avoid mutating the caller's data.
