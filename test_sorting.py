"""
Unit tests for sorting algorithms in sorting.py.

Covers: empty list, single element, already sorted, reverse sorted,
duplicates, negative numbers, large random list.

All five algorithms are exercised through pytest.mark.parametrize.
"""

from __future__ import annotations

import random

import pytest

from sorting import (
    bubble_sort,
    heap_sort,
    insertion_sort,
    merge_sort,
    quick_sort,
)

# ---------------------------------------------------------------------------
# Parametrize over all five algorithms
# ---------------------------------------------------------------------------

ALL_ALGORITHMS = [
    pytest.param(bubble_sort, id="bubble_sort"),
    pytest.param(quick_sort, id="quick_sort"),
    pytest.param(merge_sort, id="merge_sort"),
    pytest.param(heap_sort, id="heap_sort"),
    pytest.param(insertion_sort, id="insertion_sort"),
]


# ---------------------------------------------------------------------------
# Shared test cases
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("sort_fn", ALL_ALGORITHMS)
class TestSortingAlgorithms:
    """Test suite exercised against every sorting algorithm."""

    def test_empty_list(self, sort_fn):
        assert sort_fn([]) == []

    def test_single_element(self, sort_fn):
        assert sort_fn([42]) == [42]

    def test_already_sorted(self, sort_fn):
        arr = [1, 2, 3, 4, 5]
        assert sort_fn(arr) == [1, 2, 3, 4, 5]

    def test_reverse_sorted(self, sort_fn):
        arr = [5, 4, 3, 2, 1]
        assert sort_fn(arr) == [1, 2, 3, 4, 5]

    def test_duplicates(self, sort_fn):
        arr = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
        assert sort_fn(arr) == sorted(arr)

    def test_all_duplicates(self, sort_fn):
        arr = [7, 7, 7, 7]
        assert sort_fn(arr) == [7, 7, 7, 7]

    def test_negative_numbers(self, sort_fn):
        arr = [-3, -1, -4, -1, -5, -9, -2, -6]
        assert sort_fn(arr) == sorted(arr)

    def test_mixed_positive_and_negative(self, sort_fn):
        arr = [3, -1, 0, -5, 2, -2, 4]
        assert sort_fn(arr) == sorted(arr)

    def test_two_elements_sorted(self, sort_fn):
        assert sort_fn([1, 2]) == [1, 2]

    def test_two_elements_unsorted(self, sort_fn):
        assert sort_fn([2, 1]) == [1, 2]

    def test_large_random_list(self, sort_fn):
        rng = random.Random(42)
        arr = [rng.randint(-10_000, 10_000) for _ in range(1_000)]
        assert sort_fn(arr) == sorted(arr)

    def test_does_not_mutate_input(self, sort_fn):
        """Algorithms must return a new list and leave the original intact."""
        original = [5, 3, 1, 4, 2]
        original_copy = original[:]
        result = sort_fn(original)
        assert original == original_copy, "Input list was mutated"
        assert result == [1, 2, 3, 4, 5]

    def test_returns_new_list(self, sort_fn):
        """The returned object must not be the same object as the input."""
        arr = [1, 2, 3]
        result = sort_fn(arr)
        assert result is not arr

    def test_floats(self, sort_fn):
        arr = [3.14, 2.71, 1.41, 0.57]
        assert sort_fn(arr) == sorted(arr)

    def test_strings(self, sort_fn):
        arr = ["banana", "apple", "cherry", "date"]
        assert sort_fn(arr) == sorted(arr)
