"""Tests for fibonacci.py."""

from __future__ import annotations

import sys
from io import StringIO
from pathlib import Path

import pytest

from fibonacci import (
    fibonacci,
    format_line,
    generate_fibonacci,
    print_numbers,
    write_to_file,
)


# ---------------------------------------------------------------------------
# fibonacci()
# ---------------------------------------------------------------------------


class TestFibonacci:
    """Unit tests for the fibonacci() single-value function."""

    @pytest.mark.parametrize(
        "n, expected",
        [
            (0, 0),
            (1, 1),
            (2, 1),
            (3, 2),
            (4, 3),
            (5, 5),
            (6, 8),
            (7, 13),
            (8, 21),
            (9, 34),
            (10, 55),
        ],
    )
    def test_base_and_small_values(self, n: int, expected: int) -> None:
        assert fibonacci(n) == expected

    def test_larger_known_value(self) -> None:
        # F(20) = 6765  (well-known reference)
        assert fibonacci(20) == 6765

    def test_larger_known_value_50(self) -> None:
        # F(50) = 12586269025
        assert fibonacci(50) == 12586269025

    def test_negative_raises(self) -> None:
        with pytest.raises(ValueError, match="non-negative"):
            fibonacci(-1)

    def test_negative_large_raises(self) -> None:
        with pytest.raises(ValueError):
            fibonacci(-100)

    def test_returns_int(self) -> None:
        assert isinstance(fibonacci(10), int)


# ---------------------------------------------------------------------------
# generate_fibonacci()
# ---------------------------------------------------------------------------


class TestGenerateFibonacci:
    """Tests for the batch generator."""

    def test_first_ten(self) -> None:
        expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
        assert generate_fibonacci(10) == expected

    def test_count_zero(self) -> None:
        assert generate_fibonacci(0) == []

    def test_count_one(self) -> None:
        assert generate_fibonacci(1) == [0]

    def test_count_two(self) -> None:
        assert generate_fibonacci(2) == [0, 1]

    def test_length_matches_count(self) -> None:
        for count in (1, 10, 100, 1000):
            assert len(generate_fibonacci(count)) == count

    def test_generates_1000_numbers(self) -> None:
        result = generate_fibonacci(1000)
        assert len(result) == 1000

    def test_first_element_is_zero(self) -> None:
        result = generate_fibonacci(1000)
        assert result[0] == 0

    def test_second_element_is_one(self) -> None:
        result = generate_fibonacci(1000)
        assert result[1] == 1

    def test_known_value_at_index_20(self) -> None:
        result = generate_fibonacci(1000)
        assert result[20] == 6765

    def test_known_value_at_index_50(self) -> None:
        result = generate_fibonacci(1000)
        assert result[50] == 12586269025

    def test_recurrence_relation_holds(self) -> None:
        """F(n) = F(n-1) + F(n-2) for all valid n."""
        result = generate_fibonacci(1000)
        for i in range(2, len(result)):
            assert result[i] == result[i - 1] + result[i - 2], (
                f"Recurrence failed at index {i}"
            )

    def test_consistent_with_single_fibonacci(self) -> None:
        """generate_fibonacci must agree with fibonacci() for the first 100 values."""
        batch = generate_fibonacci(100)
        for i, val in enumerate(batch):
            assert val == fibonacci(i), f"Mismatch at index {i}"

    def test_negative_count_returns_empty(self) -> None:
        assert generate_fibonacci(-5) == []

    def test_all_non_negative(self) -> None:
        result = generate_fibonacci(1000)
        assert all(v >= 0 for v in result)

    def test_strictly_increasing_after_index_1(self) -> None:
        result = generate_fibonacci(1000)
        # F(1) == F(2) == 1, but from index 2 onward values are strictly increasing
        for i in range(3, len(result)):
            assert result[i] > result[i - 1], (
                f"Not strictly increasing at index {i}"
            )


# ---------------------------------------------------------------------------
# format_line()
# ---------------------------------------------------------------------------


class TestFormatLine:
    def test_f0(self) -> None:
        assert format_line(0, 0) == "F(0) = 0"

    def test_f1(self) -> None:
        assert format_line(1, 1) == "F(1) = 1"

    def test_large_index(self) -> None:
        assert format_line(999, 42) == "F(999) = 42"


# ---------------------------------------------------------------------------
# write_to_file()
# ---------------------------------------------------------------------------


class TestWriteToFile:
    def test_creates_file(self, tmp_path: Path) -> None:
        dest = tmp_path / "out.txt"
        write_to_file([0, 1, 1], dest)
        assert dest.exists()

    def test_file_content(self, tmp_path: Path) -> None:
        dest = tmp_path / "out.txt"
        write_to_file([0, 1, 1, 2, 3], dest)
        lines = dest.read_text(encoding="utf-8").splitlines()
        assert lines == [
            "F(0) = 0",
            "F(1) = 1",
            "F(2) = 1",
            "F(3) = 2",
            "F(4) = 3",
        ]

    def test_file_line_count_1000(self, tmp_path: Path) -> None:
        dest = tmp_path / "fib1000.txt"
        numbers = generate_fibonacci(1000)
        write_to_file(numbers, dest)
        lines = dest.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 1000

    def test_file_ends_with_newline(self, tmp_path: Path) -> None:
        dest = tmp_path / "out.txt"
        write_to_file([0, 1], dest)
        raw = dest.read_text(encoding="utf-8")
        assert raw.endswith("\n")

    def test_empty_list(self, tmp_path: Path) -> None:
        dest = tmp_path / "empty.txt"
        write_to_file([], dest)
        assert dest.read_text(encoding="utf-8") == "\n"

    def test_overwrites_existing(self, tmp_path: Path) -> None:
        dest = tmp_path / "out.txt"
        dest.write_text("old content", encoding="utf-8")
        write_to_file([0], dest)
        assert dest.read_text(encoding="utf-8") == "F(0) = 0\n"


# ---------------------------------------------------------------------------
# print_numbers()
# ---------------------------------------------------------------------------


class TestPrintNumbers:
    def test_prints_correct_lines(self, capsys: pytest.CaptureFixture) -> None:
        print_numbers([0, 1, 1, 2, 3])
        captured = capsys.readouterr()
        assert captured.out == "F(0) = 0\nF(1) = 1\nF(2) = 1\nF(3) = 2\nF(4) = 3\n"

    def test_prints_empty(self, capsys: pytest.CaptureFixture) -> None:
        print_numbers([])
        captured = capsys.readouterr()
        assert captured.out == ""

    def test_prints_1000_lines(self, capsys: pytest.CaptureFixture) -> None:
        numbers = generate_fibonacci(1000)
        print_numbers(numbers)
        captured = capsys.readouterr()
        lines = captured.out.splitlines()
        assert len(lines) == 1000
        assert lines[0] == "F(0) = 0"
        assert lines[1] == "F(1) = 1"
        assert lines[999].startswith("F(999) = ")
