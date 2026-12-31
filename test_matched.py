import unittest
from helios import replay,duration
from matched import scale,shared

class MatchedTests(unittest.TestCase):
    def test_scale(self):
        rows=[(10,5000,50),(20,5000,150)]
        for target in (.6,.75,.9):
            speed=scale(rows,target,2)
            self.assertAlmostEqual(3/(2*(10/speed)),target)
    def test_reject(self):
        with self.assertRaises(ValueError):
            scale([(1,5000,50)],.6)
        with self.assertRaises(ValueError):
            shared([],1)
    def test_fcfs(self):
        # At time zero two servers take jobs of duration 4 and 1.
        # The next two jobs start at 1 and 2, in arrival order.
        r=shared([(0,5000,y) for y in (350,50,50,350)],1,2)
        self.assertEqual((r['mean_wait_s'],r['p95_s'],r['p99_s'],r['over_2s_pct']),
                         (.75,6,6,50))
    def test_single_worker(self):
        rows=[(2,30,4),(2.01,123,567),(4,565,1),(20,7,9)]
        r=shared(rows,1.3,1)
        self.assertEqual(dict(r,policy='shortest_queue'),
                         replay(rows,({},10),'shortest_queue',1,1.3))
    def test_no_wait(self):
        self.assertEqual(shared([(0,5000,50)]*16,1)['mean_wait_s'],0)
