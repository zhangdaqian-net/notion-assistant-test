"""
Fibonacci Analysis Module
=========================

This module generates Fibonacci numbers, analyzes the convergence of
consecutive ratios toward the golden ratio, and produces an ASCII art
visualization of that convergence.

Mathematical Background
-----------------------
The Fibonacci sequence is defined by the recurrence:

    F(0) = 0
    F(1) = 1
    F(n) = F(n-1) + F(n-2)  for n >= 2

A well-known property is that the ratio F(n) / F(n-1) converges to the
golden ratio phi = (1 + sqrt(5)) / 2 ≈ 1.6180339887... as n -> infinity.

Usage
-----
Run directly::

    python fibonacci_analysis.py

Or import individual functions::

    from fibonacci_analysis import generate_fibonacci, compute_ratios
    fibs = generate_fibonacci(100)
    ratios = compute_ratios(fibs)
"""

import math


# ---------------------------------------------------------------------------
# Core computation functions
# ---------------------------------------------------------------------------


def generate_fibonacci(n: int) -> list[int]:
    """Generate the first n Fibonacci numbers.

    The sequence starts with F(0) = 0 and F(1) = 1, with every subsequent
    term defined as the sum of the two preceding terms.

    Parameters
    ----------
    n:
        How many Fibonacci numbers to generate.  Must be a non-negative
        integer.  Negative values are treated the same as zero.

    Returns
    -------
    list[int]
        A list of length ``n`` containing ``[F(0), F(1), ..., F(n-1)]``.
        Returns an empty list when ``n <= 0``, ``[0]`` when ``n == 1``, and
        ``[0, 1]`` when ``n == 2``.

    Examples
    --------
    >>> generate_fibonacci(0)
    []
    >>> generate_fibonacci(1)
    [0]
    >>> generate_fibonacci(2)
    [0, 1]
    >>> generate_fibonacci(8)
    [0, 1, 1, 2, 3, 5, 8, 13]
    """
    if n <= 0:
        return []
    if n == 1:
        return [0]
    if n == 2:
        return [0, 1]

    fibs: list[int] = [0, 1]
    for _ in range(n - 2):
        fibs.append(fibs[-1] + fibs[-2])

    return fibs


def compute_ratios(fibs: list[int]) -> list[float]:
    """Compute the ratio of each Fibonacci number to its predecessor.

    For each consecutive pair ``(F(n-1), F(n))`` where ``F(n-1) != 0``,
    the ratio ``F(n) / F(n-1)`` is computed.  Pairs where the denominator
    is zero are silently skipped (this only affects ``F(0) = 0``).

    Parameters
    ----------
    fibs:
        A list of Fibonacci numbers as returned by :func:`generate_fibonacci`.
        May be empty or contain a single element; both yield an empty result.

    Returns
    -------
    list[float]
        The sequence of ratios.  The first element is always ``F(2)/F(1) = 1``
        (once the sequence has at least three terms).

    Examples
    --------
    >>> compute_ratios([])
    []
    >>> compute_ratios([0])
    []
    >>> compute_ratios([0, 1, 1, 2, 3, 5])
    [1.0, 2.0, 1.5, 1.6666666666666667]
    """
    ratios: list[float] = []
    for i in range(1, len(fibs)):
        if fibs[i - 1] != 0:
            ratios.append(fibs[i] / fibs[i - 1])
    return ratios


def analyze_convergence(ratios: list[float]) -> dict:
    """Analyze how quickly the Fibonacci ratios converge to the golden ratio.

    Parameters
    ----------
    ratios:
        A list of ratio values as returned by :func:`compute_ratios`.
        An empty list is handled gracefully; all numeric keys will be
        ``None`` in that case.

    Returns
    -------
    dict
        A dictionary with the following keys:

        ``"golden_ratio"`` : float
            The mathematical golden ratio ``(1 + sqrt(5)) / 2``.
        ``"final_ratio"`` : float or None
            The last element of ``ratios``, or ``None`` if ``ratios`` is
            empty.
        ``"absolute_error"`` : float
            ``abs(final_ratio - golden_ratio)``, or ``math.inf`` if
            ``ratios`` is empty.
        ``"convergence_index"`` : int or None
            The first index ``i`` in ``ratios`` where
            ``abs(ratios[i] - golden_ratio) < 1e-10``, or ``None`` if
            convergence is never reached within the supplied data.

    Examples
    --------
    >>> result = analyze_convergence([])
    >>> result["golden_ratio"]
    1.618033988749895
    >>> result["final_ratio"] is None
    True

    >>> result = analyze_convergence([1.0, 2.0, 1.5, 1.6666666666666667])
    >>> result["final_ratio"]
    1.6666666666666667
    """
    golden_ratio: float = (1.0 + math.sqrt(5.0)) / 2.0

    if not ratios:
        return {
            "golden_ratio": golden_ratio,
            "final_ratio": None,
            "absolute_error": math.inf,
            "convergence_index": None,
        }

    final_ratio: float = ratios[-1]
    absolute_error: float = abs(final_ratio - golden_ratio)

    convergence_index: int | None = None
    threshold: float = 1e-10
    for i, ratio in enumerate(ratios):
        if abs(ratio - golden_ratio) < threshold:
            convergence_index = i
            break

    return {
        "golden_ratio": golden_ratio,
        "final_ratio": final_ratio,
        "absolute_error": absolute_error,
        "convergence_index": convergence_index,
    }


# ---------------------------------------------------------------------------
# ASCII visualization
# ---------------------------------------------------------------------------


def create_ascii_visualization(
    ratios: list[float],
    width: int = 70,
    height: int = 20,
) -> str:
    """Render an ASCII art chart of the ratio-convergence to the golden ratio.

    The chart plots the first ``width`` ratios (or all of them if fewer
    than ``width`` exist) on the horizontal axis and their values on the
    vertical axis.  A reference line made of ``'-'`` characters marks the
    golden ratio, while ``'*'`` characters represent actual data points.

    Layout
    ------
    * Left margin: 10 characters wide, showing axis labels (ratio values).
    * Plot area: ``width`` columns wide and ``height`` rows tall.
    * Bottom row: horizontal axis tick marks (``'|'``).

    Parameters
    ----------
    ratios:
        The sequence of ratio values produced by :func:`compute_ratios`.
        If empty, a message string is returned instead of a chart.
    width:
        Number of columns in the plot area.  Defaults to 70.
    height:
        Number of rows in the plot area.  Defaults to 20.

    Returns
    -------
    str
        A multi-line string containing the complete ASCII chart, ready for
        ``print()``.  The string ends with a newline character.

    Notes
    -----
    Because only ``width`` data points are shown, early ratios (which
    deviate most from the golden ratio) dominate the visible range.  The
    chart therefore illustrates rapid initial convergence.
    """
    if not ratios:
        return "No ratios available to visualize.\n"

    # Determine the slice of ratios to display.
    display_ratios = ratios[:width]
    n_points = len(display_ratios)

    golden_ratio: float = (1.0 + math.sqrt(5.0)) / 2.0

    # Compute axis bounds with a small padding so points never sit on the edge.
    y_min: float = min(min(display_ratios), golden_ratio)
    y_max: float = max(max(display_ratios), golden_ratio)
    y_padding = (y_max - y_min) * 0.08 or 0.1  # fallback when range == 0
    y_min -= y_padding
    y_max += y_padding
    y_range: float = y_max - y_min

    def value_to_row(value: float) -> int:
        """Map a y-value to a grid row (0 = top, height-1 = bottom)."""
        fraction = (value - y_min) / y_range
        # Invert so that higher values appear at the top.
        return int((1.0 - fraction) * (height - 1))

    golden_row: int = value_to_row(golden_ratio)

    # Initialise a 2-D grid filled with spaces.
    grid: list[list[str]] = [[" "] * width for _ in range(height)]

    # Draw the golden-ratio reference line first (lower priority than data).
    if 0 <= golden_row < height:
        for col in range(width):
            grid[golden_row][col] = "-"

    # Plot data points (overwrite the reference line where they coincide).
    for col, ratio in enumerate(display_ratios):
        row = value_to_row(ratio)
        if 0 <= row < height:
            grid[row][col] = "*"

    # Build the label margin (10 characters) + plot row for each grid row.
    MARGIN = 10
    lines: list[str] = []

    # Title
    lines.append("Fibonacci Ratio Convergence to the Golden Ratio".center(MARGIN + width))
    lines.append("")

    for row_idx, row_cells in enumerate(grid):
        # Compute the y-value that corresponds to this row.
        fraction = 1.0 - row_idx / (height - 1)
        label_value = y_min + fraction * y_range

        # Mark special rows.
        if row_idx == golden_row:
            label = f"{label_value:8.6f}*"
        else:
            label = f"{label_value:9.6f} "

        lines.append(label.rjust(MARGIN) + "|" + "".join(row_cells))

    # Horizontal axis.
    lines.append(" " * MARGIN + "+" + "-" * width)

    # Axis tick labels: show approximate index values.
    tick_positions = [0, n_points // 4, n_points // 2, 3 * n_points // 4, n_points - 1]
    tick_row_parts: list[str] = [" " * (MARGIN + 1)]
    prev_end = 0
    for pos in tick_positions:
        label = str(pos)
        # Place each label roughly under the corresponding column.
        spaces_needed = pos - prev_end
        if spaces_needed > 0:
            tick_row_parts.append(" " * spaces_needed)
        tick_row_parts.append(label)
        prev_end = pos + len(label)
    lines.append("".join(tick_row_parts))

    # Axis label.
    x_axis_label = "Index (first {} ratios shown)".format(n_points)
    lines.append(" " * (MARGIN + 1) + x_axis_label)

    # Legend.
    lines.append("")
    lines.append(f"  Legend:  * = F(n)/F(n-1)     - = golden ratio ({golden_ratio:.10f})")
    lines.append(f"           * on the label row marks the golden-ratio reference line")

    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> None:
    """Run the full Fibonacci analysis pipeline and print results.

    Steps
    -----
    1. Generate the first 2000 Fibonacci numbers.
    2. Compute the consecutive ratios F(n) / F(n-1).
    3. Analyze convergence toward the golden ratio.
    4. Print a summary of key statistics.
    5. Print an ASCII art visualization of the convergence.
    """
    print("=" * 80)
    print("FIBONACCI ANALYSIS".center(80))
    print("=" * 80)
    print()

    # --- Step 1: Generate -------------------------------------------------------
    n = 2000
    print(f"Generating the first {n} Fibonacci numbers ...")
    fibs = generate_fibonacci(n)
    print(f"  Done.  F(0) = {fibs[0]},  F(1) = {fibs[1]},  ...,  F({n-1}) = {fibs[-1]}")
    print()

    # --- Step 2: Compute ratios -------------------------------------------------
    print("Computing consecutive ratios F(n) / F(n-1) ...")
    ratios = compute_ratios(fibs)
    print(f"  Done.  {len(ratios)} ratios computed.")
    if len(ratios) >= 5:
        print(f"  First five ratios: {[round(r, 6) for r in ratios[:5]]}")
        print(f"  Last  five ratios: {[round(r, 15) for r in ratios[-5:]]}")
    print()

    # --- Step 3: Analyze convergence --------------------------------------------
    print("Analyzing convergence ...")
    stats = analyze_convergence(ratios)
    print(f"  Golden ratio   (exact):  {stats['golden_ratio']:.15f}")
    print(f"  Final ratio  (F(n)/F(n-1)):  {stats['final_ratio']:.15f}")
    print(f"  Absolute error           :  {stats['absolute_error']:.6e}")
    if stats["convergence_index"] is not None:
        idx = stats["convergence_index"]
        print(
            f"  Convergence index        :  {idx}  "
            f"(|ratio - phi| < 1e-10 first reached at index {idx})"
        )
        print(f"  That corresponds to      :  F({idx + 1}) / F({idx})")
    else:
        print("  Convergence index        :  not reached within the dataset")
    print()

    # --- Step 4: First few Fibonacci numbers ------------------------------------
    print("First 20 Fibonacci numbers:")
    for i, f in enumerate(fibs[:20]):
        print(f"  F({i:2d}) = {f}")
    print()

    # --- Step 5: ASCII visualization --------------------------------------------
    print("ASCII Visualization")
    print("-" * 80)
    visualization = create_ascii_visualization(ratios, width=70, height=20)
    print(visualization)

    print("=" * 80)
    print("Analysis complete.")
    print("=" * 80)


if __name__ == "__main__":
    main()
