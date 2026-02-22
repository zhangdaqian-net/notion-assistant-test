"""Compute and output Fibonacci numbers."""

from __future__ import annotations

import sys
from pathlib import Path

OUTPUT_FILE = Path("fibonacci_output.txt")
COUNT = 1000


def fibonacci(n: int) -> int:
    """Return the nth Fibonacci number (0-indexed).

    F(0) = 0, F(1) = 1, F(n) = F(n-1) + F(n-2) for n >= 2.

    Args:
        n: Non-negative integer index.

    Raises:
        ValueError: If n is negative.

    Examples:
        >>> fibonacci(0)
        0
        >>> fibonacci(1)
        1
        >>> fibonacci(10)
        55
    """
    if n < 0:
        raise ValueError(f"n must be non-negative, got {n}")

    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def generate_fibonacci(count: int) -> list[int]:
    """Return a list of the first `count` Fibonacci numbers starting from F(0).

    Args:
        count: Number of Fibonacci values to generate.

    Returns:
        List of Fibonacci numbers [F(0), F(1), ..., F(count-1)].
    """
    if count <= 0:
        return []

    results: list[int] = []
    a, b = 0, 1
    for _ in range(count):
        results.append(a)
        a, b = b, a + b
    return results


def format_line(index: int, value: int) -> str:
    """Format a single Fibonacci output line."""
    return f"F({index}) = {value}"


def write_to_file(numbers: list[int], path: Path) -> None:
    """Write formatted Fibonacci numbers to a file.

    Args:
        numbers: List of Fibonacci values where index i corresponds to F(i).
        path: Destination file path.
    """
    lines = [format_line(i, v) for i, v in enumerate(numbers)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def print_numbers(numbers: list[int]) -> None:
    """Print formatted Fibonacci numbers to stdout."""
    for i, v in enumerate(numbers):
        print(format_line(i, v))


def main() -> None:
    """Compute the first COUNT Fibonacci numbers, print them, and write to file."""
    numbers = generate_fibonacci(COUNT)
    print_numbers(numbers)
    write_to_file(numbers, OUTPUT_FILE)
    print(f"\nWrote {COUNT} Fibonacci numbers to {OUTPUT_FILE}", file=sys.stderr)


if __name__ == "__main__":
    main()
