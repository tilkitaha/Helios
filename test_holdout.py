import unittest
from holdout import pool,inputs
from matched import shared

class HoldoutTests(unittest.TestCase):
    def test_splits(self):
        self.assertEqual([(n,len(r)) for n,_,r in inputs()],[('code',200000),('conv',200000)])
    def test_reserved_worker(self):
        for v in pool([(0,5000,50)]*3,1,10,1):
            self.assertAlmostEqual(v,3.03)
    def test_parallel(self):
        self.assertEqual(pool([(0,5000,50)]*2,1,10,2),(1.01,1.01))
    def test_equivalent(self):
        rows=[(i/20,50,i+1) for i in range(150)]
        ref=shared(rows,1.1,3)
        self.assertEqual(pool(rows,1.1,0,3),(ref['p95_s'],ref['p99_s']))
    def test_negative(self):
        with self.assertRaises(ValueError):
            pool([(0,1,1)],1,-1)
