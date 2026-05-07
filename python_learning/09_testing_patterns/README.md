# 09 Testing Patterns

A pytest deep-dive covering the patterns you will use every day in production Python.

## What you will learn

| Pattern | File |
|---|---|
| `@pytest.mark.parametrize` with IDs | `test_parametrize.py` |
| `pytest.raises` for exception assertions | `test_parametrize.py` |
| `tmp_path` — isolated temp directories | `test_fixtures.py` |
| `monkeypatch` — environment & builtins | `test_fixtures.py` |
| Fixture factories | `test_fixtures.py` |
| Module-scoped fixtures | `test_fixtures.py` |
| `MagicMock` — replace dependencies | `test_mocking.py` |
| `assert_called_once_with`, `call_count` | `test_mocking.py` |
| `side_effect` — errors and sequences | `test_mocking.py` |
| `patch.object` | `test_mocking.py` |
| `AsyncMock` for async code | `test_async.py` |
| `asyncio.gather` in tests | `test_async.py` |
| `asyncio.wait_for` timeout assertion | `test_async.py` |

## Project structure

```
09_testing_patterns/
├── pyproject.toml
├── README.md
├── src/
│   └── testing_patterns/
│       ├── __init__.py
│       └── examples.py       ← complete source code under test
└── tests/
    ├── conftest.py            ← shared fixtures
    ├── test_parametrize.py    ← parametrize patterns
    ├── test_fixtures.py       ← fixture patterns
    ├── test_mocking.py        ← mock patterns
    └── test_async.py          ← async testing
```

## Getting started

```bash
uv sync --dev
uv run pytest -v

# With coverage
uv run pytest --cov=testing_patterns --cov-report=term-missing
```

## JS → Python mapping

```js
// Jest parametrize equivalent
test.each([
  [0, 0], [1, 1], [5, 5],
])("fibonacci(%i) = %i", (n, expected) => {
  expect(fibonacci(n)).toBe(expected);
});
```

```python
# pytest
@pytest.mark.parametrize("n, expected", [(0, 0), (1, 1), (5, 5)])
def test_fibonacci(n: int, expected: int) -> None:
    assert fibonacci(n) == expected
```

```js
// Jest mock
const client = { fetch: jest.fn().mockResolvedValue({ id: 1 }) };
```

```python
# pytest + MagicMock
client = MagicMock()
client.fetch.return_value = {"id": 1}
```

## Key takeaways

- `autouse=True` on a fixture applies it to every test in scope automatically — use for teardown/reset.
- Fixture scopes (`function` → `class` → `module` → `session`) control how often setup/teardown runs.
- `monkeypatch` changes are automatically reverted after each test — no manual cleanup needed.
- `AsyncMock` is required when the code under test **awaits** the mock; `MagicMock` will fail with a coroutine error.
- `asyncio_mode = "auto"` in `pyproject.toml` removes the need for `@pytest.mark.asyncio` decorators.
