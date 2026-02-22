"""Tests for fizzbuzz."""

import pytest

from fizzbuzz import fizzbuzz


@pytest.mark.parametrize("n, expected", [
    (1, "1"),
    (2, "2"),
    (4, "4"),
    (7, "7"),
    (11, "11"),
    (13, "13"),
    (14, "14"),
])
def test_regular_numbers(n: int, expected: str) -> None:
    """Numbers not divisible by 3 or 5 are returned as strings."""
    assert fizzbuzz(n) == expected


@pytest.mark.parametrize("n", [3, 6, 9, 12, 18, 21])
def test_multiples_of_3(n: int) -> None:
    """Multiples of 3 (but not 5) return 'Fizz'."""
    assert fizzbuzz(n) == "Fizz"


@pytest.mark.parametrize("n", [5, 10, 20, 25, 35])
def test_multiples_of_5(n: int) -> None:
    """Multiples of 5 (but not 3) return 'Buzz'."""
    assert fizzbuzz(n) == "Buzz"


@pytest.mark.parametrize("n", [15, 30, 45, 60, 75])
def test_multiples_of_15(n: int) -> None:
    """Multiples of both 3 and 5 return 'FizzBuzz'."""
    assert fizzbuzz(n) == "FizzBuzz"


def test_edge_case_one() -> None:
    """1 is neither divisible by 3 nor 5."""
    assert fizzbuzz(1) == "1"


def test_edge_case_fifteen() -> None:
    """15 is the first FizzBuzz number."""
    assert fizzbuzz(15) == "FizzBuzz"
