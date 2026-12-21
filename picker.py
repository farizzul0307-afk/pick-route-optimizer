"""Warehouse picking route optimiser.

A picker starts at the depot, visits every shelf location on an order, and comes back.
Distances are real walking distances around the shelves (breadth first search on a grid),
not straight lines. Four ways of ordering the stops are compared:

  as_given       visit in the order the lines were printed
  nearest        always walk to the closest unvisited location
  nearest_2opt   nearest, then keep reversing parts of the route while that shortens it
  optimal        exact answer (Held-Karp), only practical for about 12 stops or fewer
"""
import argparse
import random
from collections import deque
from itertools import combinations

# '#' shelf, '.' walkway, 'D' depot. Five double-width shelf blocks with a cross aisle at each end.
LAYOUT = [
    "....................",
    "....................",
    ".##..##..##..##..##.",
    ".##..##..##..##..##.",
    ".##..##..##..##..##.",
    ".##..##..##..##..##.",
    ".##..##..##..##..##.",
    ".##..##..##..##..##.",
    ".##..##..##..##..##.",
    "....................",
    "....................",
    "D...................",
]


class Warehouse:
    def __init__(self, layout=LAYOUT):
        self.grid = [list(r) for r in layout]
        self.h, self.w = len(self.grid), len(self.grid[0])
        self.depot = next((x, y) for y, r in enumerate(self.grid) for x, c in enumerate(r) if c == "D")
        self.shelves = [(x, y) for y, r in enumerate(self.grid) for x, c in enumerate(r) if c == "#"]

    def walkable(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.grid[y][x] != "#"

    def access(self, cell):
        """Walkway cells a picker can stand on to reach this cell."""
        x, y = cell
        if self.walkable(x, y):
            return [cell]
        return [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if self.walkable(x + dx, y + dy)]

    def distances_from(self, cell):
        """Steps from the nearest access point of `cell` to every walkway cell."""
        start = self.access(cell)
        dist = {c: 0 for c in start}
        queue = deque(start)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if self.walkable(*n) and n not in dist:
                    dist[n] = dist[(x, y)] + 1
                    queue.append(n)
        return dist

    def matrix(self, stops):
        """Walking distance between every pair of stops. stops[0] must be the depot."""
        m = [[0] * len(stops) for _ in stops]
        for i, a in enumerate(stops):
            da = self.distances_from(a)
            for j, b in enumerate(stops):
                if i != j:
                    m[i][j] = min(da[c] for c in self.access(b))
        return m


def tour_length(m, order):
    """order is a list of stop indexes without the depot (index 0). Route is depot, order, depot."""
    path = [0] + list(order) + [0]
    return sum(m[a][b] for a, b in zip(path, path[1:]))


def as_given(m):
    return list(range(1, len(m)))


def nearest(m):
    left, order, here = set(range(1, len(m))), [], 0
    while left:
        here = min(left, key=lambda j: (m[here][j], j))
        order.append(here)
        left.remove(here)
    return order


def two_opt(m, order):
    order = list(order)
    improved = True
    while improved:
        improved = False
        for i, j in combinations(range(len(order)), 2):
            candidate = order[:i] + order[i:j + 1][::-1] + order[j + 1:]
            if tour_length(m, candidate) < tour_length(m, order):
                order, improved = candidate, True
    return order


def optimal(m):
    """Held-Karp dynamic programme: exact shortest round trip."""
    n = len(m) - 1  # stops excluding depot
    if n == 0:
        return []
    INF = float("inf")
    best = {(1 << i, i): (m[0][i + 1], None) for i in range(n)}
    for size in range(2, n + 1):
        for subset in combinations(range(n), size):
            mask = sum(1 << i for i in subset)
            for last in subset:
                prev_mask = mask ^ (1 << last)
                options = [(best[(prev_mask, p)][0] + m[p + 1][last + 1], p) for p in subset if p != last]
                best[(mask, last)] = min(options)
    full = (1 << n) - 1
    total, last = min((best[(full, i)][0] + m[i + 1][0], i) for i in range(n))
    order, mask = [], full
    while last is not None:
        order.append(last + 1)
        prev = best[(mask, last)][1]
        mask ^= 1 << last
        last = prev
    return order[::-1]


METHODS = {
    "as_given": as_given,
    "nearest": nearest,
    "nearest_2opt": lambda m: two_opt(m, nearest(m)),
    "optimal": optimal,
}


def random_order(wh, rng, n):
    return rng.sample(wh.shelves, n)


def compare(n_orders=200, picks=8, seed=1):
    wh, rng = Warehouse(), random.Random(seed)
    totals = {k: 0 for k in METHODS}
    for _ in range(n_orders):
        stops = [wh.depot] + random_order(wh, rng, picks)
        m = wh.matrix(stops)
        for name, fn in METHODS.items():
            totals[name] += tour_length(m, fn(m))
    return {k: v / n_orders for k, v in totals.items()}


def main(argv=None):
    p = argparse.ArgumentParser(description="Compare picking route methods on random orders.")
    p.add_argument("--orders", type=int, default=200)
    p.add_argument("--picks", type=int, default=8)
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args(argv)
    avg = compare(a.orders, a.picks, a.seed)
    best = avg["optimal"]
    print(f"{a.orders} random orders, {a.picks} picks each, seed {a.seed}")
    print(f"{'method':<14}{'avg steps':>10}{'vs optimal':>12}")
    for name, v in avg.items():
        print(f"{name:<14}{v:>10.1f}{(v / best - 1) * 100:>11.1f}%")


if __name__ == "__main__":
    main()
