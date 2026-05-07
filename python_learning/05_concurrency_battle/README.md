# Project 05: Concurrency Battle

Benchmark threading vs multiprocessing vs asyncio on CPU-bound and I/O-bound tasks.

## What You'll Build

A set of concurrent runners that execute tasks in different ways and return `(results, elapsed_seconds)`:

- **Sequential** — baseline, one task at a time
- **Threading** — `ThreadPoolExecutor` (best for I/O-bound work, limited by GIL for CPU)
- **Multiprocessing** — `ProcessPoolExecutor` (bypasses GIL, best for CPU-bound work)
- **Asyncio** — `asyncio.gather()` (best for async I/O, single thread, no overhead)

## Concepts Covered

| Concept | Python API |
|---|---|
| Thread pool | `concurrent.futures.ThreadPoolExecutor` |
| Process pool | `concurrent.futures.ProcessPoolExecutor` |
| Async gather | `asyncio.gather()` |
| Timing | `time.time()` |
| GIL implications | CPU vs I/O bound task behavior |
| Generic types | `TypeVar`, `Callable[[int], T]` |

## Setup

```bash
uv sync
```

## What to Implement

Open `src/concurrency_battle/runners.py` and implement the four `# TODO` functions:

1. **`run_sequential`** — plain loop with `time.time()` measurement
2. **`run_threaded`** — `ThreadPoolExecutor` with `.map()`
3. **`run_multiprocess`** — `ProcessPoolExecutor` with `.map()`
4. **`run_async`** — `asyncio.gather()` with `async_io_task`

The task definitions (`tasks.py`) are complete — implement only the runners.

## Running Tests

```bash
uv run pytest
uv run pytest -v
```

## Expected Results (what tests verify)

- Threading gives correct results for I/O-bound tasks
- Multiprocessing gives correct results for CPU-bound tasks
- Async concurrent execution is faster than sequential for I/O-bound tasks
- Threading concurrent execution is faster than sequential for I/O-bound tasks

## Key Takeaways

- The **GIL** (Global Interpreter Lock) means threads cannot run Python bytecode in parallel — threading only helps when threads spend time waiting (I/O, sleep, C extensions)
- **ProcessPoolExecutor** spawns real OS processes — each has its own GIL, so CPU-bound work scales with cores
- **asyncio** is single-threaded but cooperative — `await` yields control, allowing other coroutines to run; zero context-switch overhead
- **Rule of thumb**: asyncio for network I/O, multiprocessing for CPU, threading for legacy blocking I/O
- `executor.map()` is the simplest API — it preserves order and re-raises exceptions from worker threads/processes
