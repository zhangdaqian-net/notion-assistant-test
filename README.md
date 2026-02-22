# Fibonacci Analysis

A Python program that generates Fibonacci numbers, analyzes the convergence of consecutive ratios toward the golden ratio, and visualizes the convergence with ASCII art.

## Features

- **Fibonacci Generation**: Generates the first 2000 Fibonacci numbers using an iterative approach
- **Golden Ratio Analysis**: Computes F(n)/F(n-1) ratios and measures convergence to phi = (1 + sqrt(5)) / 2
- **ASCII Visualization**: Renders a terminal-friendly chart showing how ratios converge to the golden ratio
- **Comprehensive Tests**: 48 unit tests covering edge cases, boundary conditions, and correctness

## Quick Start

```bash
# Run the analysis
python fibonacci_analysis.py

# Run the tests
python -m pytest test_fibonacci_analysis.py -v
# or
python -m unittest test_fibonacci_analysis -v
```

## Project Structure

| File | Description |
|---|---|
| `fibonacci_analysis.py` | Main module with Fibonacci generation, ratio analysis, and ASCII visualization |
| `test_fibonacci_analysis.py` | Comprehensive unit tests (unittest) |
| `README.md` | This file |

## API

### `generate_fibonacci(n: int) -> list[int]`

Generates the first `n` Fibonacci numbers. Returns `[]` for `n <= 0`.

### `compute_ratios(fibs: list[int]) -> list[float]`

Computes consecutive ratios F(n)/F(n-1), skipping division by zero.

### `analyze_convergence(ratios: list[float]) -> dict`

Returns a dict with `golden_ratio`, `final_ratio`, `absolute_error`, and `convergence_index`.

### `create_ascii_visualization(ratios, width=70, height=20) -> str`

Renders an ASCII chart of ratio convergence. Uses `*` for data points and `-` for the golden ratio reference line.

## Key Findings

- The ratio F(n)/F(n-1) converges to the golden ratio (1.6180339887...) extremely quickly
- Convergence to within 1e-10 of phi is reached by approximately index 24
- With 2000 Fibonacci numbers, the ratio matches phi to full double-precision accuracy

## Requirements

Python 3.10+ (uses `list[int]` type hints and `int | None` union syntax). No external dependencies.
