"""
Comprehensive unit tests for fibonacci_analysis.py.

Tests are organized into four classes:
  - TestGenerateFibonacci
  - TestComputeRatios
  - TestAnalyzeConvergence
  - TestAsciiVisualization

Run with:
    python -m pytest test_fibonacci_analysis.py -v
  or:
    python -m unittest test_fibonacci_analysis -v
"""

import math
import unittest

from fibonacci_analysis import (
    analyze_convergence,
    compute_ratios,
    create_ascii_visualization,
    generate_fibonacci,
)


# ---------------------------------------------------------------------------
# Helper: build the first n Fibonacci numbers using a reference algorithm
# that is independent of the module under test.
# ---------------------------------------------------------------------------

def _ref_fibonacci(n):
    """Pure-Python reference implementation (no external deps)."""
    if n <= 0:
        return []
    if n == 1:
        return [0]
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq


GOLDEN_RATIO = (1 + math.sqrt(5)) / 2


# ===========================================================================
# 1. generate_fibonacci
# ===========================================================================

class TestGenerateFibonacci(unittest.TestCase):
    """Tests for generate_fibonacci(n)."""

    # --- boundary / edge cases ---

    def test_negative_n_returns_empty_list(self):
        self.assertEqual(generate_fibonacci(-1), [])

    def test_zero_returns_empty_list(self):
        self.assertEqual(generate_fibonacci(0), [])

    def test_n_equal_1_returns_list_with_zero(self):
        self.assertEqual(generate_fibonacci(1), [0])

    def test_n_equal_2_returns_zero_and_one(self):
        self.assertEqual(generate_fibonacci(2), [0, 1])

    # --- known sequence ---

    def test_n_equal_10_known_sequence(self):
        expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
        self.assertEqual(generate_fibonacci(10), expected)

    # --- return type ---

    def test_return_type_is_list(self):
        result = generate_fibonacci(5)
        self.assertIsInstance(result, list)

    def test_all_elements_are_integers(self):
        for value in generate_fibonacci(20):
            self.assertIsInstance(value, int)

    # --- recurrence relation ---

    def test_recurrence_relation_holds(self):
        fibs = generate_fibonacci(15)
        for i in range(2, len(fibs)):
            self.assertEqual(
                fibs[i],
                fibs[i - 1] + fibs[i - 2],
                msg=f"Recurrence failed at index {i}",
            )

    # --- length ---

    def test_length_equals_n(self):
        for n in (1, 2, 5, 10, 50):
            self.assertEqual(len(generate_fibonacci(n)), n)

    # --- large n: length, first/last elements ---

    def test_large_n_100_length(self):
        fibs = generate_fibonacci(100)
        self.assertEqual(len(fibs), 100)

    def test_large_n_100_first_elements(self):
        fibs = generate_fibonacci(100)
        self.assertEqual(fibs[:5], [0, 1, 1, 2, 3])

    def test_large_n_100_last_element_known_value(self):
        # F(99) = 218922995834555169026 (0-indexed, so the 100th element)
        fibs = generate_fibonacci(100)
        self.assertEqual(fibs[-1], 218922995834555169026)

    def test_large_n_100_second_to_last_element_known_value(self):
        # F(98) = 135301852344706746049
        fibs = generate_fibonacci(100)
        self.assertEqual(fibs[-2], 135301852344706746049)

    # --- n=2000 ---

    def test_n_2000_length(self):
        fibs = generate_fibonacci(2000)
        self.assertEqual(len(fibs), 2000)

    def test_n_2000_first_elements(self):
        fibs = generate_fibonacci(2000)
        self.assertEqual(fibs[:4], [0, 1, 1, 2])

    def test_n_2000_recurrence_spot_check(self):
        fibs = generate_fibonacci(2000)
        # Spot-check a few positions deep in the sequence.
        for i in (500, 1000, 1500, 1999):
            self.assertEqual(fibs[i], fibs[i - 1] + fibs[i - 2])

    # --- matches reference implementation ---

    def test_matches_reference_for_n_30(self):
        self.assertEqual(generate_fibonacci(30), _ref_fibonacci(30))


# ===========================================================================
# 2. compute_ratios
# ===========================================================================

class TestComputeRatios(unittest.TestCase):
    """Tests for compute_ratios(fibs)."""

    # --- edge cases ---

    def test_empty_list_returns_empty(self):
        self.assertEqual(compute_ratios([]), [])

    def test_single_element_returns_empty(self):
        self.assertEqual(compute_ratios([0]), [])

    def test_two_elements_skips_division_by_zero(self):
        # [0, 1] -> F(0)=0 is the denominator for the only possible ratio;
        # division by zero must be skipped, so result is [].
        self.assertEqual(compute_ratios([0, 1]), [])

    def test_three_elements_returns_one_ratio(self):
        # [0, 1, 1]: ratio = F(2)/F(1) = 1/1 = 1.0; F(0)=0 is skipped.
        result = compute_ratios([0, 1, 1])
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0], 1.0, places=10)

    # --- return type ---

    def test_return_type_is_list(self):
        self.assertIsInstance(compute_ratios([0, 1, 1, 2]), list)

    def test_elements_are_floats(self):
        for ratio in compute_ratios(generate_fibonacci(10)):
            self.assertIsInstance(ratio, float)

    # --- known ratios for the first 10 Fibonacci numbers ---

    def test_known_ratios_first_10_fibonacci(self):
        fibs = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
        # Non-zero denominators start at index 1 (value 1).
        # Ratios: 1/1, 2/1, 3/2, 5/3, 8/5, 13/8, 21/13, 34/21
        expected = [
            1 / 1,   # F(2)/F(1)
            2 / 1,   # F(3)/F(2)  -- but F(2)=1, not 0, so included
            3 / 2,
            5 / 3,
            8 / 5,
            13 / 8,
            21 / 13,
            34 / 21,
        ]
        result = compute_ratios(fibs)
        self.assertEqual(len(result), len(expected))
        for i, (r, e) in enumerate(zip(result, expected)):
            self.assertAlmostEqual(r, e, places=10, msg=f"Ratio mismatch at index {i}")

    # --- all ratios are positive ---

    def test_all_ratios_positive(self):
        ratios = compute_ratios(generate_fibonacci(50))
        for i, r in enumerate(ratios):
            self.assertGreater(r, 0, msg=f"Non-positive ratio at index {i}: {r}")

    # --- ratios converge toward golden ratio ---

    def test_ratios_converge_toward_golden_ratio(self):
        ratios = compute_ratios(generate_fibonacci(100))
        # The last ratio should be very close to phi.
        self.assertAlmostEqual(ratios[-1], GOLDEN_RATIO, places=10)

    # --- non-Fibonacci inputs (positive integers) ---

    def test_simple_non_fibonacci_positive_list(self):
        # [1, 2, 4, 8] -> ratios: 2/1=2.0, 4/2=2.0, 8/4=2.0
        result = compute_ratios([1, 2, 4, 8])
        self.assertEqual(len(result), 3)
        for r in result:
            self.assertAlmostEqual(r, 2.0, places=10)


# ===========================================================================
# 3. analyze_convergence
# ===========================================================================

class TestAnalyzeConvergence(unittest.TestCase):
    """Tests for analyze_convergence(ratios)."""

    # --- return structure ---

    def test_returns_dict(self):
        ratios = compute_ratios(generate_fibonacci(20))
        self.assertIsInstance(analyze_convergence(ratios), dict)

    def test_result_has_required_keys(self):
        required_keys = {"golden_ratio", "final_ratio", "absolute_error", "convergence_index"}
        ratios = compute_ratios(generate_fibonacci(20))
        result = analyze_convergence(ratios)
        self.assertEqual(set(result.keys()), required_keys)

    # --- golden_ratio field ---

    def test_golden_ratio_value(self):
        ratios = compute_ratios(generate_fibonacci(20))
        result = analyze_convergence(ratios)
        self.assertAlmostEqual(result["golden_ratio"], GOLDEN_RATIO, places=15)

    # --- final_ratio field ---

    def test_final_ratio_equals_last_ratio(self):
        ratios = compute_ratios(generate_fibonacci(20))
        result = analyze_convergence(ratios)
        self.assertAlmostEqual(result["final_ratio"], ratios[-1], places=15)

    # --- absolute_error field ---

    def test_absolute_error_is_nonnegative(self):
        ratios = compute_ratios(generate_fibonacci(20))
        result = analyze_convergence(ratios)
        self.assertGreaterEqual(result["absolute_error"], 0)

    def test_absolute_error_equals_abs_diff_from_golden(self):
        ratios = compute_ratios(generate_fibonacci(20))
        result = analyze_convergence(ratios)
        expected_error = abs(ratios[-1] - GOLDEN_RATIO)
        self.assertAlmostEqual(result["absolute_error"], expected_error, places=15)

    def test_high_precision_error_with_2000_fibs(self):
        # With 2000 Fibonacci numbers the last ratio should be indistinguishable
        # from phi in double-precision floating point.
        ratios = compute_ratios(generate_fibonacci(2000))
        result = analyze_convergence(ratios)
        self.assertLess(result["absolute_error"], 1e-15)

    # --- convergence_index field ---

    def test_convergence_index_is_not_none_for_valid_ratios(self):
        ratios = compute_ratios(generate_fibonacci(50))
        result = analyze_convergence(ratios)
        self.assertIsNotNone(result["convergence_index"])

    def test_convergence_index_is_reasonable_small_number(self):
        # Convergence should be achieved well before the end of a 50-element
        # ratio list (index should be < len(ratios)).
        ratios = compute_ratios(generate_fibonacci(50))
        result = analyze_convergence(ratios)
        self.assertGreaterEqual(result["convergence_index"], 0)
        self.assertLess(result["convergence_index"], len(ratios))

    # --- empty ratios ---

    def test_empty_ratios_returns_none_final_ratio(self):
        result = analyze_convergence([])
        self.assertIsNone(result["final_ratio"])

    def test_empty_ratios_returns_inf_absolute_error(self):
        result = analyze_convergence([])
        self.assertEqual(result["absolute_error"], math.inf)

    def test_empty_ratios_returns_none_convergence_index(self):
        result = analyze_convergence([])
        self.assertIsNone(result["convergence_index"])

    def test_empty_ratios_golden_ratio_still_set(self):
        result = analyze_convergence([])
        self.assertAlmostEqual(result["golden_ratio"], GOLDEN_RATIO, places=15)


# ===========================================================================
# 4. create_ascii_visualization
# ===========================================================================

class TestAsciiVisualization(unittest.TestCase):
    """Tests for create_ascii_visualization(ratios, width=70, height=20)."""

    def _get_ratios(self, n=30):
        return compute_ratios(generate_fibonacci(n))

    # --- basic return type and content ---

    def test_returns_string(self):
        self.assertIsInstance(create_ascii_visualization(self._get_ratios()), str)

    def test_returns_non_empty_string(self):
        result = create_ascii_visualization(self._get_ratios())
        self.assertTrue(len(result) > 0)

    def test_contains_newlines(self):
        result = create_ascii_visualization(self._get_ratios())
        self.assertIn("\n", result)

    def test_is_multi_line(self):
        result = create_ascii_visualization(self._get_ratios())
        lines = result.splitlines()
        self.assertGreater(len(lines), 1)

    # --- data-point character ---

    def test_contains_asterisk_data_points(self):
        result = create_ascii_visualization(self._get_ratios())
        self.assertIn("*", result)

    # --- golden-ratio line character ---

    def test_contains_dash_golden_ratio_line(self):
        result = create_ascii_visualization(self._get_ratios())
        self.assertIn("-", result)

    # --- custom dimensions ---

    def test_custom_width_respected(self):
        result = create_ascii_visualization(self._get_ratios(), width=40)
        # The plot area is 40 columns wide, plus a 10-char margin and separator.
        # Verify the visualization is produced and narrower than the default.
        default_result = create_ascii_visualization(self._get_ratios(), width=70)
        default_max = max(len(line) for line in default_result.splitlines())
        custom_max = max(len(line) for line in result.splitlines())
        self.assertLess(custom_max, default_max)

    def test_custom_height_respected(self):
        result = create_ascii_visualization(self._get_ratios(), height=10)
        # The body of the plot should have at most `height` rows; headers,
        # footers, axis labels, and legend add extra lines.
        lines = result.splitlines()
        self.assertLessEqual(len(lines), 10 + 10)  # allow up to 10 header/footer lines

    def test_default_width_is_70(self):
        default_result = create_ascii_visualization(self._get_ratios())
        explicit_result = create_ascii_visualization(self._get_ratios(), width=70)
        self.assertEqual(default_result, explicit_result)

    def test_default_height_is_20(self):
        default_result = create_ascii_visualization(self._get_ratios())
        explicit_result = create_ascii_visualization(self._get_ratios(), height=20)
        self.assertEqual(default_result, explicit_result)

    # --- empty ratios robustness ---

    def test_empty_ratios_does_not_raise(self):
        try:
            result = create_ascii_visualization([])
        except Exception as exc:  # noqa: BLE001
            self.fail(
                f"create_ascii_visualization([]) raised an unexpected exception: {exc}"
            )

    def test_empty_ratios_returns_string(self):
        result = create_ascii_visualization([])
        self.assertIsInstance(result, str)

    # --- single-element ratios robustness ---

    def test_single_ratio_does_not_raise(self):
        try:
            create_ascii_visualization([1.5])
        except Exception as exc:  # noqa: BLE001
            self.fail(
                f"create_ascii_visualization([1.5]) raised an unexpected exception: {exc}"
            )

    # --- larger input produces a visualization ---

    def test_large_input_produces_visualization(self):
        ratios = compute_ratios(generate_fibonacci(200))
        result = create_ascii_visualization(ratios)
        self.assertIn("*", result)
        self.assertIn("\n", result)


# ===========================================================================
# Entry point
# ===========================================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
