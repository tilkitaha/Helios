"""Paired non-overlapping replay. Run from HELIOS/."""
import csv
import hashlib
from pathlib import Path
from statistics import median
from helios import read, fit, replay

def windows(rows):
    if len(rows)!=250000:
        raise ValueError('Expected 250000 rows')
    for start in range(50000,250000,40000):
        yield start,rows[start:start+40000]

def verify():
    for line in Path('inputs.sha256').read_text().splitlines():
        digest,name=line.split()
        if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)

def run():
    verify()
    results=[]
    for name,speed in [('code',1),('conv',.3),('conv',.4)]:
        rows=read(name+'.csv')
        model=fit(rows[:10000],rows[10000][0])
        for offset,block in windows(rows):
            for p in ['shortest_queue','predicted']:
                r=replay(block,model,p,speed=speed)
                results.append(dict(trace=name,first_row=offset+1,**r))
        for metric in ('p95_s','p99_s'):
            last=results[-10:]
            delta=[b[metric]-a[metric] for a,b in zip(last[::2],last[1::2])]
            print(name,speed,metric,'median',round(median(delta),4),
                  'paired differences',[round(v,4) for v in delta],flush=True)
    with open('windows.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)

if __name__=='__main__':
    run()
