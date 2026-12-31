import unittest
from helios import fit, route, replay, read, duration
from hashlib import sha256
from pathlib import Path
from collections import deque

class TestReplay(unittest.TestCase):
    def test_input(self):
        self.assertEqual(len(read()),50000)
        self.assertEqual(sha256(Path('trace.csv').read_bytes()).hexdigest(),
            '331f1a0608f561d648d73b90b0e921aea0dfe3b7591c5d7564396ee8224f2010')
    def test_serial(self):
        r=replay([(0,5000,50)]*2,({},50),'predicted',1)
        self.assertEqual((r['mean_wait_s'],r['p95_s']),(0.5,2))
    def test_parallel(self):
        for p in ['round_robin','shortest_queue','predicted']:
            self.assertEqual(replay([(0,5000,50)]*2,({},50),p,2)['mean_wait_s'],0)
    def test_censor(self):
        self.assertEqual(fit([(0,5000,50),(0,5000,1000)],1)[1],50)
    def test_blind(self):
        def choose(hidden):
            return route('predicted',2,[deque([(hidden,0,.4)]),deque([(1,0,.6)])],.1)
        self.assertEqual(choose(100),choose(.2))
    def test_speed(self):
        self.assertEqual(replay([(0,5000,50),(1,5000,50)],({},50),
                                 'round_robin',1,2)['mean_wait_s'],.25)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            replay([],({},1),'predicted')
