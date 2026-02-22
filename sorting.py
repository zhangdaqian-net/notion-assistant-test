"""
Sorting algorithms implemented as pure functions.

Each function accepts a list and returns a new sorted list,
leaving the original input unchanged.
"""

from __future__ import annotations


def bubble_sort(arr: list) -> list:
    """Sort using bubble sort (O(n^2) time, O(n) space).

    Repeatedly swaps adjacent elements that are out of order until
    the list is fully sorted.

    Args:
        arr: Input list of comparable elements.

    Returns:
        A new sorted list.

    Examples:
        >>> bubble_sort([3, 1, 2])
        [1, 2, 3]
        >>> bubble_sort([])
        []
    """
    result = list(arr)
    n = len(result)
    for i in range(n):
        swapped = False
        for j in range(n - 1 - i):
            if result[j] > result[j + 1]:
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result


def quick_sort(arr: list) -> list:
    """Sort using quick sort (O(n log n) average, O(n^2) worst-case).

    Recursively partitions the list around a pivot chosen as the
    middle element.

    Args:
        arr: Input list of comparable elements.

    Returns:
        A new sorted list.

    Examples:
        >>> quick_sort([3, 1, 2])
        [1, 2, 3]
        >>> quick_sort([])
        []
    """
    if len(arr) <= 1:
        return list(arr)
    pivot = arr[len(arr) // 2]
    less = [x for x in arr if x < pivot]
    equal = [x for x in arr if x == pivot]
    greater = [x for x in arr if x > pivot]
    return quick_sort(less) + equal + quick_sort(greater)


def merge_sort(arr: list) -> list:
    """Sort using merge sort (O(n log n) time, O(n) space).

    Recursively divides the list in half, sorts each half, then
    merges the sorted halves.

    Args:
        arr: Input list of comparable elements.

    Returns:
        A new sorted list.

    Examples:
        >>> merge_sort([3, 1, 2])
        [1, 2, 3]
        >>> merge_sort([])
        []
    """
    if len(arr) <= 1:
        return list(arr)
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left: list, right: list) -> list:
    """Merge two sorted lists into one sorted list."""
    result: list = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def heap_sort(arr: list) -> list:
    """Sort using heap sort (O(n log n) time, O(n) space).

    Builds a max-heap from a copy of the list, then extracts the
    maximum element repeatedly to produce a sorted sequence.

    Args:
        arr: Input list of comparable elements.

    Returns:
        A new sorted list.

    Examples:
        >>> heap_sort([3, 1, 2])
        [1, 2, 3]
        >>> heap_sort([])
        []
    """
    result = list(arr)
    n = len(result)

    # Build max-heap
    for i in range(n // 2 - 1, -1, -1):
        _sift_down(result, i, n)

    # Extract elements one by one
    for end in range(n - 1, 0, -1):
        result[0], result[end] = result[end], result[0]
        _sift_down(result, 0, end)

    return result


def _sift_down(arr: list, root: int, end: int) -> None:
    """Sift the element at `root` down to restore the max-heap property."""
    while True:
        largest = root
        left = 2 * root + 1
        right = 2 * root + 2
        if left < end and arr[left] > arr[largest]:
            largest = left
        if right < end and arr[right] > arr[largest]:
            largest = right
        if largest == root:
            break
        arr[root], arr[largest] = arr[largest], arr[root]
        root = largest


def insertion_sort(arr: list) -> list:
    """Sort using insertion sort (O(n^2) time, O(n) space).

    Builds the sorted list one element at a time by inserting each
    element into its correct position among the already-sorted elements.

    Args:
        arr: Input list of comparable elements.

    Returns:
        A new sorted list.

    Examples:
        >>> insertion_sort([3, 1, 2])
        [1, 2, 3]
        >>> insertion_sort([])
        []
    """
    result = list(arr)
    for i in range(1, len(result)):
        key = result[i]
        j = i - 1
        while j >= 0 and result[j] > key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = key
    return result
