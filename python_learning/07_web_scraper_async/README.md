# 07 Web Scraper Async

Async HTTP fetching and HTML parsing — **aiohttp** + **BeautifulSoup4**.

## What you will learn

| Concept | Tool |
|---|---|
| Async HTTP client | `aiohttp.ClientSession` |
| Timeout handling | `asyncio.timeout()` context manager |
| Concurrency control | `asyncio.Semaphore` |
| Concurrent tasks | `asyncio.gather()` |
| HTML parsing | `BeautifulSoup` |
| DOM traversal | `find()`, `find_all()`, `get_text()` |
| Testing async code | `pytest-asyncio`, mocking `ClientSession` |

## Project structure

```
07_web_scraper_async/
├── pyproject.toml
├── README.md
├── src/
│   └── web_scraper/
│       ├── __init__.py
│       ├── fetcher.py    ← implement the TODO blocks
│       └── parser.py     ← implement the TODO blocks
└── tests/
    ├── conftest.py       ← shared HTML fixtures
    └── test_scraper.py   ← complete — run to verify your code
```

## Getting started

```bash
uv sync --dev
uv run pytest
```

## JS → Python mapping

```js
// JS fetch API
const res = await fetch(url);
const html = await res.text();
```

```python
# Python aiohttp — must use an explicit session
async with aiohttp.ClientSession() as session:
    async with session.get(url) as resp:
        html = await resp.text()
```

```js
// JS: Promise.all for concurrency, no built-in limit
await Promise.all(urls.map(fetch));
```

```python
# Python: asyncio.gather + Semaphore for limited concurrency
semaphore = asyncio.Semaphore(5)
async def bounded(url):
    async with semaphore:
        return await fetch_url(session, url)
results = await asyncio.gather(*[bounded(u) for u in urls])
```

## Key takeaways

- `asyncio.timeout()` (Python 3.11+) replaces `asyncio.wait_for()` — use it as a context manager.
- Always reuse a single `ClientSession` across requests; creating one per request is wasteful.
- `asyncio.Semaphore` is the idiomatic way to limit concurrency (equivalent to `p-limit` in Node.js).
- Mock `aiohttp.ClientSession` in tests — never make real HTTP calls in unit tests.
