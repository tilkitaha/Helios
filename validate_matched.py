"""Audit workload scaling, pairing and counts in the saved experiment."""
import csv
from math import isclose,fsum
from helios import duration,read
from windows import windows,verify

def audit():
    verify()
    with open('matched.csv',newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==90
    for name in ('code','conv'):
        for index,block in windows(read(name+'.csv')):
            base=fsum(duration(x,y) for t,x,y in block)/(16*(block[-1][0]-block[0][0]))
            for target in (.6,.75,.9):
                group=[r for r in rows if r['trace']==name and
                       int(r['first_row'])==index+1 and float(r['load'])==target]
                assert [r['policy'] for r in group]==['shortest_queue','predicted','shared_fifo']
                assert len({r['speed'] for r in group})==1
                for r in group:
                    assert int(r['n'])==40000
                    assert isclose(base*float(r['speed']),target,rel_tol=1e-12)
                    assert 0<float(r['p95_s'])<=float(r['p99_s'])
    print('All 90 rows verified')

if __name__=='__main__':
    audit()
