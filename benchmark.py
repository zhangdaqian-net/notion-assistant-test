"""
Benchmark script for sorting algorithms.

Tests all five algorithms against random arrays of sizes 100, 1000, and 10000.
Each (algorithm, size) pair is timed 3 times; the average is reported.

Usage:
    python benchmark.py
"""

from __future__ import annotations

import random
import time

from sorting import (
    bubble_sort,
    heap_sort,
    insertion_sort,
    merge_sort,
    quick_sort,
)

ALGORITHMS = [
    ("bubble_sort", bubble_sort),
    ("quick_sort", quick_sort),
    ("merge_sort", merge_sort),
    ("heap_sort", heap_sort),
    ("insertion_sort", insertion_sort),
]

SIZES = [100, 1_000, 10_000]
RUNS = 3


def generate_array(size: int, seed: int = 0) -> list[int]:
    """Return a reproducible random list of integers."""
    rng = random.Random(seed)
    return [rng.randint(0, size * 10) for _ in range(size)]


def time_algorithm(sort_fn, arr: list[int], runs: int) -> float:
    """Return the average elapsed time (seconds) over `runs` executions."""
    total = 0.0
    for _ in range(runs):
        data = list(arr)  # fresh copy per run so sorting cost is accurate
        start = time.perf_counter()
        sort_fn(data)
        total += time.perf_counter() - start
    return total / runs


def format_time(seconds: float) -> str:
    """Format a duration for compact display."""
    if seconds >= 1.0:
        return f"{seconds:.4f} s "
    if seconds >= 1e-3:
        return f"{seconds * 1e3:.4f} ms"
    return f"{seconds * 1e6:.4f} us"


def run_benchmarks() -> list[tuple[str, int, float]]:
    """Run all benchmarks and return (algorithm, size, avg_seconds) triples."""
    results: list[tuple[str, int, float]] = []
    for size in SIZES:
        arr = generate_array(size)
        for name, fn in ALGORITHMS:
            avg = time_algorithm(fn, arr, RUNS)
            results.append((name, size, avg))
    return results


def print_table(results: list[tuple[str, int, float]]) -> None:
    """Print benchmark results as a formatted table."""
    col_algo = 16
    col_size = 10
    col_time = 14

    header = (
        f"{'Algorithm':<{col_algo}} "
        f"{'Array size':>{col_size}} "
        f"{'Avg time ({} runs)':>{col_time}}".format(RUNS)
    )
    separator = "-" * len(header)

    print(separator)
    print(header)
    print(separator)

    prev_size = None
    for name, size, avg in results:
        if prev_size is not None and size != prev_size:
            print()  # blank line between size groups
        print(
            f"{name:<{col_algo}} "
            f"{size:>{col_size},} "
            f"{format_time(avg):>{col_time}}"
        )
        prev_size = size

    print(separator)


if __name__ == "__main__":
    print(f"Benchmarking sorting algorithms ({RUNS} runs each)\n")
    results = run_benchmarks()
    print_table(results)
