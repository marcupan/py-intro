"""
Chapter 10: Concurrency
========================
Python's concurrency model from a JS/TS developer's perspective.

CRITICAL concept: The Global Interpreter Lock (GIL)
  - Python has ONE lock that prevents multiple threads from executing
    Python bytecode simultaneously.
  - CPU-bound tasks: threads do NOT run in parallel — GIL is held during computation.
  - I/O-bound tasks: threads DO help — GIL is released during system calls (network, disk).

JS comparison:
  JS has a single thread + event loop (no GIL needed).
  Python has multiple threads BUT the GIL serializes CPU-bound execution.
  To achieve true CPU parallelism in Python, use multiprocessing (separate processes).
"""

from __future__ import annotations

import queue
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from multiprocessing import Array, Process, Queue, Value
from typing import Any


# ---------------------------------------------------------------------------
# 1. GIL — Global Interpreter Lock
# ---------------------------------------------------------------------------
# The GIL is a mutex inside CPython that protects the interpreter's internal
# state. Only one thread can execute Python bytecode at a time.
#
# WHY does the GIL exist?
#   CPython's memory management (reference counting) is not thread-safe.
#   The GIL is a simple solution: hold one lock, avoid data races in the
#   interpreter itself.
#
# CONSEQUENCE:
#   CPU-bound task (computing prime numbers, matrix math, compression):
#     Thread A holds the GIL -> does computation -> Thread B waits -> no speedup.
#   I/O-bound task (reading file, HTTP request, database query):
#     Thread A starts read syscall -> releases GIL -> Thread B runs ->
#     Thread A resumes when data arrives -> real concurrency!
#
# BYPASSES:
#   - multiprocessing: each process has its OWN Python interpreter + GIL
#   - C extensions (numpy, etc.) release the GIL explicitly
#   - asyncio: single-threaded cooperative concurrency (Chapter 11)


def cpu_bound_task(n: int) -> int:
    """Simulate a CPU-bound task: count up to n. GIL prevents true parallelism."""
    count = 0
    for _ in range(n):
        count += 1
    return count


def io_bound_task(duration: float, label: str) -> str:
    """Simulate an I/O-bound task: sleep releases the GIL."""
    time.sleep(duration)  # GIL released during sleep (system call)
    return f"{label} done after {duration}s"


# ---------------------------------------------------------------------------
# 2. threading — Thread, Lock, RLock, Semaphore, Event, Condition
# ---------------------------------------------------------------------------

def demonstrate_basic_thread() -> list[str]:
    """Run two threads that append to a list (no shared state — safe here)."""
    results: list[str] = []

    def worker(name: str, delay: float) -> None:
        time.sleep(delay)
        results.append(f"worker-{name} done")

    threads = [
        threading.Thread(target=worker, args=("A", 0.05)),
        threading.Thread(target=worker, args=("B", 0.01)),
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()  # wait for all threads to finish

    return results


# ---------------------------------------------------------------------------
# 3. Thread safety — race conditions and Lock
# ---------------------------------------------------------------------------
# A race condition occurs when multiple threads read-modify-write shared state
# without synchronization.
#
# JS: single-threaded, no data races (async code is not concurrent at CPU level).
# Python threads: true preemptive multithreading — data races ARE possible.

def demonstrate_race_condition(num_threads: int = 10, increments: int = 1000) -> int:
    """
    Demonstrate a race condition: counter ends up less than expected.
    Multiple threads increment without a lock — some increments get lost.

    NOTE: In CPython the GIL sometimes prevents visible data races for simple
    operations, but this is an implementation detail, NOT a guarantee.
    Production code MUST use locks for any shared mutable state.
    """
    counter = 0

    def unsafe_increment() -> None:
        nonlocal counter
        for _ in range(increments):
            # Read-modify-write is NOT atomic even in Python
            temp = counter  # thread A reads 5
            temp += 1  # thread A computes 6
            counter = temp  # thread B may have written 6 already — A overwrites!

    threads = [threading.Thread(target=unsafe_increment) for _ in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    return counter  # may be less than num_threads * increments


def demonstrate_thread_safe_counter(num_threads: int = 10, increments: int = 1000) -> int:
    """
    Thread-safe counter using Lock.
    `with lock:` is the Python equivalent of acquiring/releasing a mutex.
    """
    counter = 0
    lock = threading.Lock()

    def safe_increment() -> None:
        nonlocal counter
        for _ in range(increments):
            with lock:  # acquire lock — only one thread enters at a time
                counter += 1  # critical section — safe!
            # lock released automatically on exit from `with` block

    threads = [threading.Thread(target=safe_increment) for _ in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    return counter  # always == num_threads * increments


# ---------------------------------------------------------------------------
# 4. RLock, Semaphore, Event, Condition
# ---------------------------------------------------------------------------

def demonstrate_semaphore(max_concurrent: int = 3, total_tasks: int = 8) -> list[str]:
    """
    Semaphore limits concurrent access to a resource.
    JS analogy: a connection pool with a maximum size.
    """
    semaphore = threading.Semaphore(max_concurrent)
    results: list[str] = []
    result_lock = threading.Lock()

    def limited_task(task_id: int) -> None:
        with semaphore:  # blocks if max_concurrent tasks are already running
            time.sleep(0.01)
            with result_lock:
                results.append(f"task-{task_id}")

    threads = [threading.Thread(target=limited_task, args=(i,)) for i in range(total_tasks)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    return results


def demonstrate_event() -> list[str]:
    """
    Event — one thread signals another to proceed.
    Like Promise.resolve() signaling waiting code.
    """
    event = threading.Event()
    log: list[str] = []
    lock = threading.Lock()

    def waiter() -> None:
        event.wait()  # block until event.set() is called
        with lock:
            log.append("waiter: event received, proceeding")

    def setter() -> None:
        time.sleep(0.02)
        with lock:
            log.append("setter: signaling event")
        event.set()  # unblock all waiting threads

    t1 = threading.Thread(target=waiter)
    t2 = threading.Thread(target=setter)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    return log


# ---------------------------------------------------------------------------
# 5. multiprocessing — bypasses the GIL
# ---------------------------------------------------------------------------
# Each Process is a completely separate Python interpreter with its OWN GIL.
# Communication is done via Queue or Pipe (IPC — inter-process communication).
# Overhead: process startup is ~100ms — not worth it for tiny tasks.

def _cpu_worker(n: int) -> int:
    """Top-level function required for pickling (multiprocessing limitation)."""
    return cpu_bound_task(n)


def demonstrate_multiprocessing_pool(numbers: list[int]) -> list[int]:
    """
    ProcessPoolExecutor applies a CPU-bound function in parallel processes.
    Bypasses GIL — achieves TRUE parallelism on multi-core CPUs.
    """
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(_cpu_worker, numbers))
    return results


# ---------------------------------------------------------------------------
# 6. concurrent.futures — high-level API
# ---------------------------------------------------------------------------
# ThreadPoolExecutor — for I/O-bound tasks (web requests, DB queries)
# ProcessPoolExecutor — for CPU-bound tasks (math, compression, ML)
#
# Both implement the same Executor interface — easy to swap.

def demonstrate_thread_pool_map(urls: list[str], delay: float = 0.05) -> list[str]:
    """
    ThreadPoolExecutor.map() — like Promise.all() for a list of tasks.
    Preserves input order (unlike as_completed which returns results as they arrive).
    """

    def fetch_url(url: str) -> str:
        # Simulate I/O: in real code use requests.get(url) or httpx
        time.sleep(delay)
        return f"fetched: {url}"

    with ThreadPoolExecutor(max_workers=4) as executor:
        # map() blocks until ALL futures complete — like Promise.all()
        results = list(executor.map(fetch_url, urls))

    return results


def demonstrate_thread_pool_submit(tasks: list[tuple[str, float]]) -> list[str]:
    """
    submit() returns a Future — like Promise in JS.
    as_completed() yields futures as they finish (order NOT guaranteed).
    """
    results: list[str] = []

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {
            executor.submit(io_bound_task, delay, label): label
            for label, delay in tasks
        }
        for future in as_completed(futures):
            results.append(future.result())

    return results


# ---------------------------------------------------------------------------
# 7. Shared state in multiprocessing
# ---------------------------------------------------------------------------
# Regular Python objects are NOT shared between processes (copied at fork).
# Use multiprocessing.Value / Array for shared memory.

def _increment_shared_value(shared_val: "Value[int]", n: int, lock: Any) -> None:
    """Worker that safely increments a shared multiprocessing.Value."""
    for _ in range(n):
        with lock:
            shared_val.value += 1


def demonstrate_shared_value(num_processes: int = 4, increments: int = 500) -> int:
    """Use multiprocessing.Value and a Lock for cross-process shared counter."""
    shared_counter: "Value[int]" = Value("i", 0)  # 'i' = signed int
    lock = threading.Lock()  # NOTE: for multiprocessing use multiprocessing.Lock()

    # For simplicity, demonstrate the concept with threads here
    threads = [
        threading.Thread(
            target=_increment_shared_value,
            args=(shared_counter, increments, lock),
        )
        for _ in range(num_processes)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    return shared_counter.value


# ---------------------------------------------------------------------------
# 8. queue.Queue — thread-safe producer/consumer
# ---------------------------------------------------------------------------
# JS: no built-in; you'd use a custom queue or async generators.
# Python: queue.Queue is thread-safe — no Lock needed for put/get.

def demonstrate_producer_consumer(item_count: int = 5) -> list[str]:
    """
    Classic producer/consumer pattern using thread-safe queue.Queue.
    Producer puts items; consumer gets and processes them.
    """
    q: queue.Queue[str | None] = queue.Queue(maxsize=3)
    results: list[str] = []
    lock = threading.Lock()

    def producer() -> None:
        for i in range(item_count):
            q.put(f"item-{i}")  # blocks if queue is full (maxsize=3)
        q.put(None)  # sentinel to signal consumer to stop

    def consumer() -> None:
        while True:
            item = q.get()  # blocks until item is available
            if item is None:
                q.task_done()
                break
            with lock:
                results.append(f"consumed: {item}")
            q.task_done()

    p = threading.Thread(target=producer)
    c = threading.Thread(target=consumer)
    p.start()
    c.start()
    p.join()
    c.join()

    return results


# ---------------------------------------------------------------------------
# 9. CPU-bound vs I/O-bound — practical decision guide
# ---------------------------------------------------------------------------
# Task type        | Best tool           | Why
# -----------------|---------------------|--------------------------------
# HTTP requests    | ThreadPoolExecutor  | I/O-bound, GIL released
# DB queries       | ThreadPoolExecutor  | I/O-bound, GIL released
# File I/O         | ThreadPoolExecutor  | I/O-bound, GIL released
# asyncio tasks    | asyncio (Ch11)      | I/O-bound, single thread
# CPU math         | ProcessPoolExecutor | Bypasses GIL, true parallelism
# Image processing | ProcessPoolExecutor | CPU-bound
# ML inference     | ProcessPoolExecutor | CPU-bound (or GPU directly)
# Simple tasks     | threading.Thread    | Low overhead, I/O ok
#
# Rule of thumb:
#   - I/O bound (waiting on network/disk)? -> threads or async
#   - CPU bound (computing)?               -> multiprocessing
#   - Mixed, high throughput?              -> asyncio + ProcessPoolExecutor


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

def exercise_1_thread_safe_counter() -> int:
    """
    Create a counter incremented by 100 threads, 1000 times each.
    Return the final counter value.

    Requirements:
        - Must use threading.Lock to avoid race conditions.
        - Expected result: 100 * 1000 = 100_000.

    Returns:
        int: final counter value (must equal 100_000 when correct)
    """

    counter = 0
    lock = threading.Lock()

    def increment() -> None:
        nonlocal counter

        for _ in range(1000):
            with lock:
                counter += 1

    threads = [threading.Thread(target=increment) for _ in range(100)]

    for t in threads:
        t.start()

    for t in threads:
        t.join()

    return counter


def exercise_2_parallel_map(
        func: Callable[[int], int],
        data: list[int],
        workers: int = 4,
) -> list[int]:
    """
    Apply `func` to each element of `data` in parallel using ProcessPoolExecutor.
    Return the results in the same order as input (not completion order).

    Args:
        func: A pure function int -> int (must be picklable — defined at module level).
        data: List of integers to process.
        workers: Number of worker processes.

    Returns:
        list[int]: [func(x) for x in data], computed in parallel.

    Example:
        exercise_2_parallel_map(lambda x: x * 2, [1, 2, 3])  -> [2, 4, 6]
        # NOTE: lambdas are NOT picklable — use a module-level function.
    """

    with ProcessPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(func, data))


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Chapter 10: Concurrency")
    print("=" * 60)

    print("\n--- Basic threading ---")
    results = demonstrate_basic_thread()
    print(f"Thread results: {results}")

    print("\n--- Race condition demo ---")
    unsafe = demonstrate_race_condition(num_threads=5, increments=100)
    expected = 5 * 100
    print(f"Unsafe counter: {unsafe} (expected {expected})")
    print(f"Race detected: {unsafe < expected}")

    print("\n--- Thread-safe counter ---")
    safe = demonstrate_thread_safe_counter(num_threads=5, increments=100)
    print(f"Safe counter: {safe} (expected {5 * 100})")

    print("\n--- Semaphore ---")
    sem_results = demonstrate_semaphore(max_concurrent=2, total_tasks=5)
    print(f"Semaphore tasks done: {len(sem_results)}")

    print("\n--- Event ---")
    event_log = demonstrate_event()
    for entry in event_log:
        print(f"  {entry}")

    print("\n--- ThreadPoolExecutor.map() ---")
    urls = ["/api/users", "/api/posts", "/api/comments"]
    fetched = demonstrate_thread_pool_map(urls, delay=0.02)
    for r in fetched:
        print(f"  {r}")

    print("\n--- Producer/Consumer queue ---")
    consumed = demonstrate_producer_consumer(item_count=4)
    for item in consumed:
        print(f"  {item}")

    print("\nRun tests: uv run pytest tests/test_ch10.py")
    sys.exit(0)
