"""Independent small-case oracle and exact pair-set differential tests."""
import random
import unittest
from neighbors import brute_pairs, grid_pairs, count_neighbors, candidate_counts


class NeighborTests(unittest.TestCase):
    def compare(self, points, radius):
        # Explicit independent oracle for small cases.
        expected = {(i,j) for i in range(len(points))
                    for j in range(i+1,len(points))
                    if sum((a-b)**2 for a,b in zip(points[i],points[j])) <= radius**2}
        for fn in (brute_pairs, grid_pairs):
            got = list(fn(points, radius))
            self.assertEqual(set(got), expected)
            self.assertEqual(len(got), len(set(got)))
        for method in ('brute','grid'):
            self.assertEqual(count_neighbors(points,radius,method),len(expected))

    def test_empty_and_singleton(self):
        self.compare([], 5)
        self.compare([(3,4)], 5)

    def test_exact_cutoff(self):
        self.compare([(0,0),(3,4),(5,0),(6,0)],5)

    def test_adjacent_and_diagonal_cells(self):
        self.compare([(7,7),(8,8),(15,8),(16,16)],8)

    def test_negative_coordinates(self):
        self.compare([(-9,-8),(-8,-8),(-1,-1),(0,0),(8,0)],8)

    def test_duplicates(self):
        self.compare([(2,2)]*20, 1)

    def test_large_integer_exactness(self):
        base=10**50
        self.compare([(base,base),(base+3,base+4),(base+6,base)],5)

    def test_input_preserved(self):
        data=[[0,0],[1,1]]
        self.compare(data,2)
        self.assertEqual(data,[[0,0],[1,1]])

    def test_invalid_radius(self):
        for r in (0,-1,True,1.5,'2',None):
            for fn in (brute_pairs,grid_pairs):
                with self.assertRaises(ValueError): list(fn([(0,0)],r))

    def test_invalid_points(self):
        for points in ([(1,)],[(1,2,3)],[(1.5,2)],[(True,2)],['xy'],[(float('nan'),0)]):
            for fn in (brute_pairs,grid_pairs):
                with self.assertRaises(ValueError): list(fn(points,2))

    def test_invalid_method(self):
        with self.assertRaises(ValueError): count_neighbors([],1,'unknown')

    def test_seeded_pair_sets(self):
        for seed in range(100):
            rng=random.Random(seed)
            pts=[(rng.randrange(-30,31),rng.randrange(-30,31)) for _ in range(40)]
            self.compare(pts,rng.randrange(1,12))

    def test_candidate_diagnostic(self):
        self.assertEqual(candidate_counts([(0,0)]*20,8),(190,190))
        self.assertEqual(candidate_counts([(0,0),(100,100)],8),(1,0))

    def test_sparse_stress(self):
        points=[(i*20,0) for i in range(100000)]
        self.assertEqual(count_neighbors(points,8),0)
        self.assertEqual(candidate_counts(points,8)[1],0)


if __name__ == '__main__': unittest.main(verbosity=2)
