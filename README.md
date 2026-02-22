# notion-assistant-test
Test repo for Notion Assistant E2E

## Sorting Algorithms

Five sorting algorithms implemented in Python with unit tests and benchmarks.

### Algorithms

| Algorithm | Time Complexity (Avg) | Time Complexity (Worst) | Space Complexity |
|---|---|---|---|
| Bubble Sort | O(n^2) | O(n^2) | O(1) |
| Quick Sort | O(n log n) | O(n^2) | O(log n) |
| Merge Sort | O(n log n) | O(n log n) | O(n) |
| Heap Sort | O(n log n) | O(n log n) | O(n) |
| Insertion Sort | O(n^2) | O(n^2) | O(1) |

### Benchmark Results

Tested on random integer arrays, averaged over 3 runs:

| Algorithm | n=100 | n=1,000 | n=10,000 |
|---|---|---|---|
| Bubble Sort | 136 us | 17.4 ms | 2.13 s |
| Quick Sort | 43 us | 548 us | 6.88 ms |
| Merge Sort | 58 us | 736 us | 9.69 ms |
| Heap Sort | 46 us | 726 us | 11.1 ms |
| Insertion Sort | 61 us | 8.47 ms | 815 ms |

### Usage

```bash
# Run sorting benchmarks
python benchmark.py

# Run tests
python -m pytest test_sorting.py -v
```

### Files

- `sorting.py` - Sorting algorithm implementations
- `test_sorting.py` - Unit tests (75 test cases)
- `benchmark.py` - Benchmark script
