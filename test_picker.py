import itertools
import random
import unittest

import picker as pk

SMALL = [
    "D...",
    ".##.",
    ".##.",
    "....",
]


class Distances(unittest.TestCase):
    def test_walks_around_a_shelf_not_through_it(self):
        wh = pk.Warehouse(SMALL)
        d = wh.distances_from((1, 1))  # shelf cell: picker stands next to it
        self.assertEqual(d[(0, 1)], 0)
        self.assertEqual(d[(3, 3)], 5)  # five steps either way round the block; a straight line would be 2 or 3

    def test_matrix_is_symmetric_with_zero_diagonal(self):
        wh = pk.Warehouse()
        rng = random.Random(3)
        stops = [wh.depot] + pk.random_order(wh, rng, 6)
        m = wh.matrix(stops)
        for i, j in itertools.product(range(len(m)), repeat=2):
            self.assertEqual(m[i][j], m[j][i])
        self.assertTrue(all(m[i][i] == 0 for i in range(len(m))))

    def test_two_stops_in_one_aisle_are_next_to_each_other(self):
        wh = pk.Warehouse(SMALL)
        m = wh.matrix([wh.depot, (1, 1), (1, 2)])
        self.assertEqual(m[1][2], 1)


class Routes(unittest.TestCase):
    def setUp(self):
        self.wh = pk.Warehouse()
        rng = random.Random(11)
        self.matrices = [self.wh.matrix([self.wh.depot] + pk.random_order(self.wh, rng, 7)) for _ in range(15)]

    def test_every_method_visits_each_stop_exactly_once(self):
        for m in self.matrices:
            for fn in pk.METHODS.values():
                self.assertEqual(sorted(fn(m)), list(range(1, len(m))))

    def test_optimal_matches_brute_force(self):
        for m in self.matrices[:5]:
            brute = min(pk.tour_length(m, p) for p in itertools.permutations(range(1, len(m))))
            self.assertEqual(pk.tour_length(m, pk.optimal(m)), brute)

    def test_methods_never_beat_optimal_and_two_opt_never_loses_to_nearest(self):
        for m in self.matrices:
            lengths = {k: pk.tour_length(m, fn(m)) for k, fn in pk.METHODS.items()}
            self.assertLessEqual(lengths["optimal"], min(lengths.values()))
            self.assertLessEqual(lengths["nearest_2opt"], lengths["nearest"])

    def test_empty_and_single_stop_orders(self):
        wh = pk.Warehouse(SMALL)
        m = wh.matrix([wh.depot])
        self.assertEqual(pk.optimal(m), [])
        m = wh.matrix([wh.depot, (1, 1)])
        self.assertEqual(pk.optimal(m), [1])
        self.assertEqual(pk.tour_length(m, [1]), 2 * m[0][1])

    def test_compare_is_repeatable(self):
        self.assertEqual(pk.compare(20, 6, seed=5), pk.compare(20, 6, seed=5))


if __name__ == "__main__":
    unittest.main()
