"""
Chapter 11: Async/Await
========================
Python's asyncio from a JS/TS developer's perspective.

Key similarity: async/await syntax in Python looks almost identical to JS.
Key difference: Python asyncio is cooperative and single-threaded — you MUST
await to yield control. Forgetting to await a blocking call will freeze the
entire event loop (unlike JS where truly blocking code is rare).

  JS event loop  ≈  Python asyncio event loop
  Promise.all()  ≈  asyncio.gather()
  async function ≈  async def
  await promise  ≈  await coroutine
"""

from __future__ import annotations

import asyncio
import sys
import time
from collections.abc import AsyncGenerator, Coroutine
from typing import Any


# ---------------------------------------------------------------------------
# 1. Event loop — how asyncio differs from Node.js
# ---------------------------------------------------------------------------
# Node.js event loop:
#   - Single thread, runs always (server process)
#   - Non-blocking I/O via libuv (C library)
#   - Callbacks/Promises/async-await are all sugar over the same loop
#   - process.exit() to stop
#
# Python asyncio event loop:
#   - Single thread, created on demand
#   - asyncio.run() creates, runs, and closes the loop
#   - Must explicitly `await` to yield control (cooperative)
#   - Blocking code (time.sleep, requests.get) freezes the loop!
#
# Both: I/O-bound tasks benefit; CPU-bound tasks need processes.


# ---------------------------------------------------------------------------
# 2. async def and await — basic syntax
# ---------------------------------------------------------------------------
# JS:  async function fetchUser(id: number): Promise<User> { ... }
# Py:  async def fetch_user(id: int) -> User: ...
#
# async def returns a coroutine object (like a Promise before it's started).
# It does NOT execute until awaited or passed to asyncio.run() / create_task().

async def greet_async(name: str) -> str:
    """Simple async function — identical pattern to JS async function."""
    await asyncio.sleep(0)  # yield control to event loop (like Promise.resolve())
    return f"Hello, {name}!"


async def fetch_simulated(url: str, latency: float = 0.05) -> dict[str, Any]:
    """Simulate an HTTP GET — in production use aiohttp or httpx."""
    await asyncio.sleep(latency)  # simulate network latency
    return {"url": url, "status": 200, "body": f"response from {url}"}


# ---------------------------------------------------------------------------
# 3. asyncio.run() — entry point
# ---------------------------------------------------------------------------
# JS:  node script.js  (event loop starts automatically)
# Py:  asyncio.run(main())  (must explicitly start the loop)
#
# asyncio.run() creates a new event loop, runs the coroutine, and closes.
# Never call asyncio.run() inside an already-running loop (use await instead).

async def main_demo() -> None:
    """Top-level entry point for async code."""
    result = await greet_async("Python")
    print(result)


# ---------------------------------------------------------------------------
# 4. asyncio.create_task() — fire and forget vs await
# ---------------------------------------------------------------------------
# JS: const promise = fetch(url);   (starts immediately)
#     await promise;                (wait for it)
#
# Py: task = asyncio.create_task(coro())  (schedules for execution)
#     await task                          (wait for it)
#
# create_task() schedules the coroutine to run on the event loop.
# It starts running when you next await something.

async def demonstrate_create_task() -> list[str]:
    """Show the difference between sequential await and concurrent tasks."""
    results: list[str] = []

    # Sequential (like await Promise serially):
    start = time.monotonic()
    r1 = await fetch_simulated("/api/a", latency=0.05)
    r2 = await fetch_simulated("/api/b", latency=0.05)
    sequential_time = time.monotonic() - start
    results.append(f"sequential: {sequential_time:.2f}s")

    # Concurrent with create_task (like Promise.all with individual promises):
    start = time.monotonic()
    task1 = asyncio.create_task(fetch_simulated("/api/a", latency=0.05))
    task2 = asyncio.create_task(fetch_simulated("/api/b", latency=0.05))
    await task1
    await task2
    concurrent_time = time.monotonic() - start
    results.append(f"concurrent tasks: {concurrent_time:.2f}s")

    return results


# ---------------------------------------------------------------------------
# 5. asyncio.gather() — parallel execution
# ---------------------------------------------------------------------------
# JS:  Promise.all([p1, p2, p3])
# Py:  asyncio.gather(coro1(), coro2(), coro3())
#
# Both: run concurrently, wait for ALL to complete, return list of results.
# Key difference: gather() takes coroutines or tasks; Promise.all takes Promises.

async def demonstrate_gather() -> list[dict[str, Any]]:
    """Run multiple coroutines concurrently — like Promise.all()."""
    urls = ["/api/users", "/api/posts", "/api/comments"]

    # All three requests run concurrently — total time ≈ max(latencies)
    results = await asyncio.gather(
        fetch_simulated(urls[0], latency=0.05),
        fetch_simulated(urls[1], latency=0.03),
        fetch_simulated(urls[2], latency=0.04),
    )
    return list(results)


async def demonstrate_gather_with_exceptions() -> list[Any]:
    """gather() with return_exceptions=True — like Promise.allSettled()."""

    async def might_fail(n: int) -> int:
        if n % 2 == 0:
            raise ValueError(f"even number {n}")
        return n * 10

    # return_exceptions=True: failed coroutines return Exception objects
    # instead of propagating. Like Promise.allSettled() vs Promise.all().
    results = await asyncio.gather(
        might_fail(1),
        might_fail(2),  # will fail
        might_fail(3),
        return_exceptions=True,
    )
    return list(results)


# ---------------------------------------------------------------------------
# 6. asyncio.sleep() — non-blocking sleep
# ---------------------------------------------------------------------------
# JS:  await new Promise(resolve => setTimeout(resolve, ms))
#      or: await sleep(ms) (custom or from a library)
# Py:  await asyncio.sleep(seconds)   -- releases the event loop
#
# CRITICAL: time.sleep() is BLOCKING — it freezes the entire event loop!
# Always use asyncio.sleep() inside async functions.

async def demonstrate_sleep_difference() -> dict[str, float]:
    """Illustrate blocking vs non-blocking sleep impact."""
    start = time.monotonic()

    # Non-blocking sleep — other tasks can run during this
    await asyncio.sleep(0.05)

    non_blocking_time = time.monotonic() - start
    return {"non_blocking_seconds": round(non_blocking_time, 3)}


# ---------------------------------------------------------------------------
# 7. asyncio.timeout() and asyncio.wait_for() — timeout handling
# ---------------------------------------------------------------------------
# JS:  AbortController with AbortSignal, or Promise.race([fetch, timeout])
# Py:  asyncio.wait_for(coro, timeout=seconds) — raises asyncio.TimeoutError

async def fetch_with_timeout(url: str, timeout_seconds: float) -> dict[str, Any] | None:
    """Fetch with timeout — returns None on timeout."""
    try:
        # asyncio.timeout() is Python 3.11+ (preferred)
        async with asyncio.timeout(timeout_seconds):
            return await fetch_simulated(url, latency=0.1)
    except TimeoutError:
        return None


async def fetch_with_wait_for(url: str, timeout_seconds: float) -> dict[str, Any] | None:
    """Alternative: asyncio.wait_for() — works in Python 3.8+."""
    try:
        return await asyncio.wait_for(
            fetch_simulated(url, latency=0.1),
            timeout=timeout_seconds,
        )
    except asyncio.TimeoutError:
        return None


# ---------------------------------------------------------------------------
# 8. async context managers — async with
# ---------------------------------------------------------------------------
# JS:  using (TypeScript 5.2+) or manual try/finally
# Py:  async with resource: — for resources that need async setup/teardown
#
# Examples in real code:
#   async with aiohttp.ClientSession() as session:
#   async with asyncpg.create_pool(...) as pool:
#   async with aiofiles.open(path) as f:

class AsyncDatabaseConnection:
    """Simulates an async database connection (like asyncpg/aiopg)."""

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        self.connected = False

    async def __aenter__(self) -> AsyncDatabaseConnection:
        """Called on `async with` entry — async setup."""
        await asyncio.sleep(0.01)  # simulate connection latency
        self.connected = True
        return self

    async def __aexit__(self, *args: Any) -> None:
        """Called on `async with` exit — async cleanup."""
        await asyncio.sleep(0.005)  # simulate close latency
        self.connected = False

    async def query(self, sql: str) -> list[dict[str, Any]]:
        """Execute a query — must be connected."""
        if not self.connected:
            raise RuntimeError("Not connected")
        await asyncio.sleep(0.01)
        return [{"sql": sql, "rows": []}]


async def demonstrate_async_context_manager() -> dict[str, Any]:
    """Show async with for resource management."""
    async with AsyncDatabaseConnection("postgresql://localhost/mydb") as conn:
        rows = await conn.query("SELECT * FROM users")
        return {"connected": conn.connected, "rows": rows}
    # conn.connected is False here — __aexit__ was called


# ---------------------------------------------------------------------------
# 9. async iterators / generators — async for
# ---------------------------------------------------------------------------
# JS:  for await (const item of asyncIterable)
# Py:  async for item in async_generator:

async def paginated_results(total: int, page_size: int) -> AsyncGenerator[list[int], None]:
    """
    Async generator that yields pages of results.
    Simulates a paginated API or cursor-based DB fetch.
    """
    for offset in range(0, total, page_size):
        await asyncio.sleep(0.01)  # simulate API call per page
        page = list(range(offset, min(offset + page_size, total)))
        yield page


async def demonstrate_async_for() -> list[int]:
    """Consume an async generator with async for."""
    all_items: list[int] = []
    async for page in paginated_results(total=10, page_size=3):
        all_items.extend(page)
    return all_items


# ---------------------------------------------------------------------------
# 10. asyncio.Queue — async producer/consumer
# ---------------------------------------------------------------------------
# JS:  no built-in; use async generators or custom solutions
# Py:  asyncio.Queue — like queue.Queue but for async code

async def demonstrate_async_queue(item_count: int = 5) -> list[str]:
    """Async producer/consumer using asyncio.Queue."""
    q: asyncio.Queue[str | None] = asyncio.Queue(maxsize=3)
    results: list[str] = []

    async def producer() -> None:
        for i in range(item_count):
            await q.put(f"item-{i}")  # await if queue is full
        await q.put(None)  # sentinel

    async def consumer() -> None:
        while True:
            item = await q.get()  # await until item available
            if item is None:
                q.task_done()
                break
            results.append(f"processed: {item}")
            q.task_done()

    await asyncio.gather(producer(), consumer())
    return results


# ---------------------------------------------------------------------------
# 11. Key differences from JS — summary
# ---------------------------------------------------------------------------
# 1. Cooperative multitasking: MUST await to yield control.
#    JS Promises are resolved "automatically" when async I/O completes.
#    Python: if you don't await, the event loop never gets to run other tasks.
#
# 2. asyncio.run() is the entry point; JS starts its loop automatically.
#
# 3. No built-in HTTP: use `aiohttp` or `httpx` (not the stdlib `requests`).
#
# 4. asyncio.sleep(0) yields control without sleeping — useful in tight loops.

async def demonstrate_yield_control() -> list[int]:
    """
    Without await asyncio.sleep(0), a tight loop would starve other tasks.
    With it, control is yielded each iteration.
    """
    results: list[int] = []

    async def tight_task(task_id: int) -> None:
        for i in range(3):
            results.append(task_id * 10 + i)
            await asyncio.sleep(0)  # yield control — allow other tasks to run

    await asyncio.gather(tight_task(1), tight_task(2))
    return results


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

async def exercise_1_gather_with_timeout(
        tasks: list[Coroutine[Any, Any, int]],
        timeout: float,
) -> list[int | None]:
    """
    Run all coroutines concurrently. For any coroutine that exceeds `timeout`
    seconds, return None in its place. Successful results keep their value.

    Args:
        tasks: List of coroutines that each return an int.
        timeout: Per-task timeout in seconds.

    Returns:
        list[int | None]: Results in the same order as tasks.
            None for any task that timed out.

    Example:
        async def slow(): await asyncio.sleep(1.0); return 42
        async def fast(): await asyncio.sleep(0.01); return 7
        await exercise_1_gather_with_timeout([fast(), slow()], timeout=0.1)
        -> [7, None]
    """

    wrapped_tasks = [asyncio.wait_for(task, timeout) for task in tasks]

    results = await asyncio.gather(*wrapped_tasks, return_exceptions=True)

    final_results: list[int | None] = []

    for res in results:
        if isinstance(res, (asyncio.TimeoutError, TimeoutError)):
            final_results.append(None)
        elif isinstance(res, Exception):
            raise res
        else:
            final_results.append(res)

    return final_results


async def exercise_2_async_pipeline(items: list[int]) -> list[int]:
    """
    Implement a producer → transformer → consumer pipeline using asyncio.Queue.

    Pipeline:
        producer:    puts each item from `items` into a queue
        transformer: reads from queue, multiplies by 2, puts into output queue
        consumer:    reads from output queue, collects results

    Args:
        items: List of integers to process.

    Returns:
        list[int]: Transformed items [item * 2 for item in items].
            Order must be preserved.

    Example:
        await exercise_2_async_pipeline([1, 2, 3])  -> [2, 4, 6]
    """

    input_q: asyncio.Queue[int | None] = asyncio.Queue()
    output_q: asyncio.Queue[int | None] = asyncio.Queue()

    async def producer() -> None:
        for item in items:
            await input_q.put(item)
        await input_q.put(None)

    async def transformer() -> None:
        while True:
            item = await input_q.get()
            if item is None:
                await output_q.put(None)
                break
            await output_q.put(item * 2)

    async def consumer() -> list[int]:
        results = []
        while True:
            item = await output_q.get()
            if item is None:
                break
            results.append(item)
        return results

    _, _, result = await asyncio.gather(
        producer(),
        transformer(),
        consumer()
    )

    return result


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
async def _main() -> None:
    print("=" * 60)
    print("Chapter 11: Async/Await")
    print("=" * 60)

    print("\n--- Basic async/await ---")
    greeting = await greet_async("Python")
    print(greeting)

    print("\n--- Sequential vs concurrent tasks ---")
    task_results = await demonstrate_create_task()
    for r in task_results:
        print(f"  {r}")

    print("\n--- asyncio.gather() ---")
    gathered = await demonstrate_gather()
    for item in gathered:
        print(f"  {item['url']}: status {item['status']}")

    print("\n--- gather() with exceptions ---")
    mixed = await demonstrate_gather_with_exceptions()
    for item in mixed:
        if isinstance(item, Exception):
            print(f"  Error: {item}")
        else:
            print(f"  Result: {item}")

    print("\n--- Timeout ---")
    result_ok = await fetch_with_timeout("/api/fast", timeout_seconds=0.5)
    result_timeout = await fetch_with_timeout("/api/slow", timeout_seconds=0.05)
    print(f"  Fast request: {'ok' if result_ok else 'None'}")
    print(f"  Timed-out: {result_timeout}")

    print("\n--- Async context manager ---")
    db_result = await demonstrate_async_context_manager()
    print(f"  Connected during query: {not db_result['connected']}")

    print("\n--- Async for ---")
    all_items = await demonstrate_async_for()
    print(f"  All items: {all_items}")

    print("\n--- Async queue ---")
    processed = await demonstrate_async_queue(item_count=4)
    for p in processed:
        print(f"  {p}")

    print("\n--- Yield control ---")
    interleaved = await demonstrate_yield_control()
    print(f"  Interleaved results: {interleaved}")

    print("\nRun tests: uv run pytest tests/test_ch11.py")


if __name__ == "__main__":
    asyncio.run(_main())
    sys.exit(0)
