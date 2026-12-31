"""HELIOS 0.1 | deterministic offline inference replay, Python 3.11+."""
import csv
from collections import defaultdict, deque
from datetime import datetime
from math import ceil
from statistics import mean

def read(path='trace.csv'):
    with open(path, newline='') as f:
        rows = [(datetime.fromisoformat(r['TIMESTAMP']).timestamp(),
                 int(r['ContextTokens']), int(r['GeneratedTokens']))
                for r in csv.DictReader(f)]
    if not rows or any(x<1 or y<1 for _,x,y in rows) or any(
            a[0]>b[0] for a,b in zip(rows,rows[1:])):
        raise ValueError('Require positive tokens and chronological trace')
    return rows

def fit(history, cutoff):
    # Only use examples that finished by cutoff in an isolated training pool.
    bins = defaultdict(list)
    for t,x,y in history:
        if t + duration(x,y) <= cutoff:
            bins[x.bit_length()].append(y)
    prior = mean(y for values in bins.values() for y in values)
    return {k:(sum(v)+50*prior)/(len(v)+50) for k,v in bins.items()},prior

def duration(x,y):
    return x/10000 + y/100

def route(policy, i, queues, now):
    if policy == 'round_robin':
        return i % len(queues)
    if policy == 'shortest_queue':
        return min(range(len(queues)), key=lambda j:len(queues[j]))
    if policy != 'predicted':
        raise ValueError(policy)
    def work(q):
        if not q:
            return 0
        # A busy worker still has residual work even after its estimate expires.
        _,start,estimate = q[0]
        return max(.05,estimate-(now-start)) + sum(e for _,_,e in list(q)[1:])
    return min(range(len(queues)), key=lambda j:work(queues[j]))

def replay(rows, model, policy, workers=16, speed=1):
    if workers<1 or speed<=0 or not rows:
        raise ValueError('invalid workload')
    bins,prior = model
    queues = [deque() for _ in range(workers)]
    wait, latency = [], []
    for i,(t,x,y) in enumerate(rows):
        now = (t-rows[0][0])/speed
        for q in queues:
            while q and q[0][0] <= now:
                q.popleft()
        j = route(policy,i,queues,now)
        q = queues[j]
        start = q[-1][0] if q else now
        estimate = duration(x,bins.get(x.bit_length(),prior))
        finish = start+duration(x,y)
        q.append((finish,start,estimate))
        wait.append(start-now)
        latency.append(finish-now)
    latency.sort()
    n=len(rows)
    return dict(speed=speed,policy=policy,n=n,mean_wait_s=mean(wait),
                p95_s=latency[ceil(.95*n)-1],p99_s=latency[ceil(.99*n)-1],
                over_2s_pct=100*sum(v>2 for v in latency)/n)

if __name__ == '__main__':
    data=read()
    train,test=data[:10000],data[10000:]
    model=fit(train,test[0][0])
    results=[replay(test,model,p,speed=s) for s in (.75,1,1.25)
             for p in ('round_robin','shortest_queue','predicted')]
    with open('results.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)
