"""Exact 2-D integer-radius neighbor search, Python 3.9+.

Technique: spatial grouping eliminates irrelevant candidate comparisons.
Inspired by the unnecessary-traversal example in Azad et al. (2023),
https://doi.org/10.1109/MSR59073.2023.00037. This is an independent
radius-search prototype, not a reproduction of OpenFOAM's collision model.
No periodic boundaries, force evaluation, parallelism, or floating inputs.
"""
from collections import defaultdict


def _prepare(points, radius):
    """Snapshot and validate input; exact built-in integers exclude bools."""
    if type(radius) is not int or radius <= 0:
        raise ValueError('radius must be a positive integer')
    data = []
    for p in points:
        if not isinstance(p, (tuple, list)) or len(p) != 2:
            raise ValueError('each point must contain two integers')
        if any(type(v) is not int for v in p):
            raise ValueError('coordinates must be integers, not bools/floats')
        data.append((p[0], p[1]))
    return data


def brute_pairs(points, radius):
    """Yield each qualifying index pair once, with i < j.

    Time O(n^2), plus integer arithmetic cost; O(n) input snapshot.
    Generator results are streamed, so dense output is not retained.
    """
    data = _prepare(points, radius)
    r2 = radius * radius
    for i, (x, y) in enumerate(data):
        for j in range(i + 1, len(data)):
            dx, dy = x - data[j][0], y - data[j][1]
            if dx * dx + dy * dy <= r2:
                yield i, j


def grid_pairs(points, radius):
    """Yield the same pair set using cells of side length radius.

    Floor division handles negative coordinates. Search the current cell
    and its eight neighbors. Insert the current point only AFTER searching,
    so every candidate uses an earlier index and no pair is repeated.
    Expected O(n + C) time for C candidate tests with ordinary hashing,
    O(n) extra storage. Worst case O(n^2) if points crowd nearby cells.
    """
    data = _prepare(points, radius)
    cells = defaultdict(list)
    r2 = radius * radius
    for i, (x, y) in enumerate(data):
        cx, cy = x // radius, y // radius
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                # get() avoids allocating empty buckets during queries.
                for j in cells.get((cx + ox, cy + oy), ()):
                    dx, dy = x - data[j][0], y - data[j][1]
                    if dx * dx + dy * dy <= r2:
                        yield j, i
        cells[(cx, cy)].append(i)


def count_neighbors(points, radius, method='grid'):
    """Consume the full search without materializing its output pairs."""
    if method not in ('brute', 'grid'):
        raise ValueError('method must be brute or grid')
    fn = grid_pairs if method == 'grid' else brute_pairs
    return sum(1 for _ in fn(points, radius))


def candidate_counts(points, radius):
    """Untimed diagnostic: count distance tests, not qualifying neighbors."""
    data = _prepare(points, radius)
    cells = defaultdict(int)
    candidates = 0
    for x, y in data:
        cx, cy = x // radius, y // radius
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                candidates += cells.get((cx + ox, cy + oy), 0)
        cells[(cx, cy)] += 1
    n = len(data)
    return n * (n - 1) // 2, candidates


if __name__ == '__main__':
    demo = [(0, 0), (3, 4), (5, 0), (20, 20), (-3, -4)]
    for method in ('brute', 'grid'):
        print(method, 'neighbor count:', count_neighbors(demo, 5, method))
    print('Candidate tests (brute, grid):', candidate_counts(demo, 5))
