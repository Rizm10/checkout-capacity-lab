"""Hypothetical queue-policy experiment, not observed Boxing Day data."""
from collections import deque
from dataclasses import dataclass
import heapq, math, random, statistics, json

@dataclass
class Till:
    ready: bool
    opened: float = 0
    busy: bool = False
    booked: bool = False
    finish: float = 0

def trace(seed, rates=(60,120,60,60), duration=60):
    rng=random.Random(seed)
    data=[]
    for i,rate in enumerate(rates):
        if not rate: continue
        t=i*duration
        while True:
            t += rng.expovariate(rate/60)
            if t >= (i+1)*duration: break
            # Gamma distribution: hypothetical mean two minutes, CV=0.71.
            data.append((t,rng.gammavariate(2,1)))
    return data

def run(data,policy='adaptive',horizon=240,base=3,maximum=5,mean_service=2,queue_trigger=6,wait_trigger=5,hold=15,setup=2):
    n=len(data); tills=[Till(i<base or policy=='fixed5', booked=i<base or policy=='fixed5') for i in range(maximum)]
    q=deque(); waits=[]; extra=0.; service=0.; prior=0.; last=0.; maxq=0; completed=0
    events=[]; seq=0; detail=[]; actions=[]; arrival_states={}
    def add(t,kind,arg=None):
        nonlocal seq
        # completion before arrivals and policy, then dispatch.
        seq+=1; heapq.heappush(events,(t,kind,seq,arg))
    for i,(t,d) in enumerate(data):
        assert 0<=t<horizon and d>0
        add(t,1,i)
    for t in range(horizon+1): add(t,3)
    def estimate(t):
        # Estimate for new arrival, using expected durations, not future actual service draws.
        eligible=[s for s in tills if s.ready]
        if not eligible: return float('inf')
        slots=[max(0,mean_service/2) if s.busy else 0 for s in eligible]
        heapq.heapify(slots)
        for _ in q: heapq.heapreplace(slots, slots[0]+mean_service)
        return slots[0]
    def dispatch(t):
        nonlocal service
        for j,s in enumerate(tills):
            if s.ready and not s.busy and q:
                k=q.popleft(); arrival,d=data[k]
                waits.append(t-arrival); service+=d
                detail.append((arrival,t,t-arrival,*arrival_states[k]))
                s.busy=True;s.finish=t+d
                add(t+d,0,j)
    while events:
        t,kind,_,arg=heapq.heappop(events)
        extra+=(t-prior)*sum(s.booked for s in tills[base:])
        prior=t; last=t
        if kind==0:
            tills[arg].busy=False; completed+=1
        elif kind==1:
            arrival_states[arg]=(sum(s.ready for s in tills),sum(s.booked for s in tills),len(q),estimate(t))
            q.append(arg)
        elif kind==2:
            s=tills[arg];s.ready=True;s.opened=t;actions.append((t,'opened',arg))
        dispatch(t)
        maxq=max(maxq,len(q))
        if kind==3 and policy=='adaptive':
            pred=estimate(t)
            free=[i for i,s in enumerate(tills) if not s.booked]
            pending=any(s.booked and not s.ready for s in tills)
            if (len(q)>=queue_trigger or pred>wait_trigger) and free and not pending and t<horizon:
                j=free[0]; tills[j].booked=True; actions.append((t,'called',j,len(q),pred)); add(t+setup,2,j)
            elif len(q)<=2 and pred<=2:
                # Close no more than one available extra; never interrupt a customer.
                for j in range(maximum-1,base-1,-1):
                    s=tills[j]
                    if s.ready and not s.busy and t-s.opened>=hold:
                        s.ready=False;s.booked=False;actions.append((t,'closed',j,len(q),pred));break
        if t>=horizon and not q and not any(s.busy for s in tills) and completed==n: break
    assert completed==n and len(waits)==n and all(w>=-1e-9 for w in waits)
    capacity_minutes=base*last+extra
    assert service<=capacity_minutes+1e-6
    return dict(customers=n, over5=100*sum(w>5 for w in waits)/max(n,1),
                average=statistics.mean(waits) if waits else 0,
                p95=sorted(waits)[max(0,math.ceil(.95*n)-1)] if waits else 0,
                maxq=maxq,staff_minutes=capacity_minutes,extra_minutes=extra,
                utilization=100*service/capacity_minutes if capacity_minutes else 0,
                end=last, detail=detail, actions=actions)

def experiment(seeds=200):
    policies=('fixed3','adaptive','fixed5')
    results={p:[] for p in policies}
    for seed in range(seeds):
        data=trace(seed)
        for policy in policies: results[policy].append(run(data,policy))
    return {p:{k:round(statistics.mean(row[k] for row in rows),3) for k in rows[0]} for p,rows in results.items()}

if __name__=='__main__':
    # Hand-check exact, deterministic arrival and waiting behavior.
    a=run([(0,2),(0,2),(0,2),(0,2)],'fixed3',horizon=10)
    assert a['average']==.5 and a['maxq']==1 and a['over5']==0
    b=run([(0,10)]*6,'fixed3',horizon=10)
    assert b['average']==5 and b['over5']==50
    assert run([], 'adaptive', horizon=10)['extra_minutes']==0
    for seed in range(10):
        data=trace(seed)
        assert run(data,'fixed5')['average']<=run(data,'fixed3')['average']+1e-8
    result=experiment()
    print(json.dumps(result,indent=2))
    with open('results.json','w') as f: json.dump(result,f,indent=2)
