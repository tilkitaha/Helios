import unittest
from windows import verify,windows
from helios import read
from pathlib import Path

class WindowTests(unittest.TestCase):
    def test_hashes(self):
        verify()
    def test_pilot(self):
        with open('code.csv','rb') as f:
            self.assertEqual(b''.join(next(f) for _ in range(50001)),Path('trace.csv').read_bytes())
    def test_disjoint(self):
        for name in ['code','conv']:
            rows=read(name+'.csv')
            blocks=list(windows(rows))
            self.assertEqual(len(blocks),5)
            self.assertEqual([r for _,block in blocks for r in block],rows[50000:])
            for i,block in blocks:
                self.assertEqual(len(block),40000)
                self.assertLess(rows[i-1][0],block[0][0])
    def test_short(self):
        with self.assertRaises(ValueError):
            list(windows(range(249999)))
