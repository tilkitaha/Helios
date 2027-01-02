"""Frozen dispatch comparison, followed by worker overhead sensitivity."""
import csv, hashlib, itertools, sys
from pathlib import Path
from urllib.request import urlopen
from heapq import heapreplace
from math import ceil
from helios import read, fit, duration, replay
from matched import shared, scale
from windows import verify
from fetch_data import BASE

def inputs(download=False):
    verify()
    for line in Path('later.sha256').read_text().splitlines():
        digest, filename=line.split()
        path=Path(filename)
        name=path.stem.removeprefix('later_')
        if not path.exists() and download:
            with urlopen(BASE+f'AzureLLMInferenceTrace_{name}_1week.csv',timeout=120) as stream:
                header=next(stream)
                if header+b''.join(itertools.islice(stream,250000))!=Path(name+'.csv').read_bytes():
                    raise ValueError('Source prefix changed')
                data=header+b''.join(itertools.islice(stream,200000))
            if hashlib.sha256(data).hexdigest()!=digest:
                raise ValueError('Unexpected holdout')
            with path.open('xb') as f:
                f.write(data)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(filename)
        old,new=read(name+'.csv'),read(filename)
        if len(new)!=200000 or old[-1][0]>=new[0][0]:
            raise ValueError('Invalid split')
        yield name,fit(old[:10000],old[10000][0]),new

def pool(rows,speed,ms,workers=16):
    if ms<0 or workers<1 or speed<=0 or not rows:
        raise ValueError('Invalid pool')
    heap=[0.0]*workers
    lat=[]
    for t,x,y in rows:
        now=(t-rows[0][0])/speed
        end=max(now,heap[0])+ms/1000+duration(x,y)
        heapreplace(heap,end)
        lat.append(end-now)
    lat.sort()
    return tuple(lat[ceil(q*len(lat))-1] for q in (.95,.99))

def run(download=False):
    records=[]
    for name,model,rows in inputs(download):
        for off in range(0,len(rows),40000):
            block=rows[off:off+40000]
            for rho in (.6,.75,.9):
                speed=scale(block,rho)
                vals=[replay(block,model,p,speed=speed) for p in ('shortest_queue','predicted')]
                ref=shared(block,speed)
                assert pool(block,speed,0)==(ref['p95_s'],ref['p99_s'])
                for ms in (0,1,5,10,25):
                    tail=pool(block,speed,ms)
                    records.append([name,250001+off,rho,speed,ms,*(v[k] for v in vals for k in ('p95_s','p99_s')),*tail])
            print(name,off,flush=True)
    with open('holdout.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('trace first_row load speed extra_ms jsq95_s jsq99_s pred95_s pred99_s pool95_s pool99_s'.split())
        writer.writerows(records)
    for ms in (0,1,5,10,25):
        print(ms,[sum(r[9+i]<min(r[5+i],r[7+i]) for r in records if r[4]==ms) for i in (0,1)])

if __name__=='__main__':
    run('--download' in sys.argv)
