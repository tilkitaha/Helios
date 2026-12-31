"""Exploratory paired replay on v0.2 windows, standard library only."""
import csv
from heapq import heapreplace
from math import ceil, fsum
from statistics import median, mean
from helios import read, fit, duration, replay
from windows import verify, windows

def scale(rows, target, workers=16):
    span = rows[-1][0]-rows[0][0]
    if span<=0 or target<=0 or workers<1:
        raise ValueError('invalid offered load')
    return target*workers*span/fsum(duration(x,y) for _,x,y in rows)

def shared(rows,speed,workers=16):
    """Global FCFS. Heap represents simulator completion events."""
    if not rows or workers<1 or speed<=0:
        raise ValueError('invalid pool')
    free=[0.0]*workers
    waits,lat=[],[]
    for t,x,y in rows:
        arrival=(t-rows[0][0])/speed
        start=max(arrival,free[0])
        end=start+duration(x,y)
        heapreplace(free,end)
        waits.append(start-arrival)
        lat.append(end-arrival)
    lat.sort()
    n=len(rows)
    return dict(speed=speed,policy='shared_fifo',n=n,mean_wait_s=mean(waits),
                p95_s=lat[ceil(.95*n)-1],p99_s=lat[ceil(.99*n)-1],
                over_2s_pct=100*sum(v>2 for v in lat)/n)

def run():
    verify()
    results=[]
    for name in ('code','conv'):
        rows=read(name+'.csv')
        model=fit(rows[:10000],rows[10000][0])
        for rho in (.60,.75,.90):
            triples=[]
            for offset,block in windows(rows):
                speed=scale(block,rho)
                group=[replay(block,model,p,speed=speed)
                       for p in ('shortest_queue','predicted')]
                group.append(shared(block,speed))
                triples.append(group)
                results.extend(dict(trace=name,first_row=offset+1,load=rho,**r) for r in group)
            for metric in ('p95_s','p99_s'):
                diff=lambda a,b:[1000*(g[a][metric]-g[b][metric]) for g in triples]
                d=diff(1,0)
                print(name,rho,metric,'pred-JSQ ms',round(median(d),2),
                      'pred wins',sum(v<0 for v in d),'pool-JSQ ms',
                      round(median(diff(2,0)),2),'pool beats both',
                      sum(g[2][metric]<min(g[0][metric],g[1][metric]) for g in triples),flush=True)
    with open('matched.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)

if __name__=='__main__':
    run()
