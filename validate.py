import sim, diagnostic_sim as ds
import json, statistics as st, math, random
POLICIES=('fixed3','adaptive','fixed5')
def summary(rows):
    count=len(rows); total=sum(r['customers'] for r in rows)
    return dict(days=count,customers=total,
                mean_late_pct=st.mean(r['over5'] for r in rows),
                pooled_late_pct=sum(r['over5']*r['customers'] for r in rows)/total,
                daily_target_met=sum(r['over5']<=5 for r in rows),
                mean_wait=st.mean(r['average'] for r in rows),
                mean_extra_min=st.mean(r['extra_minutes'] for r in rows),
                mean_utilization=st.mean(r['utilization'] for r in rows))
def compare(peak=120,setup=2,seeds=range(1000,1500)):
    rows={p:[] for p in POLICIES}
    for i in seeds:
        data=sim.trace(i,rates=(60,peak,60,60))
        for p in POLICIES: rows[p].append(sim.run(data,p,setup=setup))
    return {p:summary(v) for p,v in rows.items()}
def qa():
    # Verify relay timing and minimum hold from event traces, and FIFO across all executions.
    for seed in range(200):
        data=sim.trace(seed)
        r=ds.run(data)
        assert all(r[k]==v for k,v in sim.run(data).items())
        opened={}; called={}; closed=set(); n=3
        for action in r['actions']:
            t,typ,j=action[:3]
            if typ=='called':
                assert j not in called and j not in opened and (action[3]>=6 or action[4]>5)
                called[j]=t
            elif typ=='opened':
                assert t-called.pop(j)==2
                opened[j]=t;n+=1;assert n<=5
            elif typ=='closed':
                assert t-opened.pop(j)>=15
                assert action[3]<=2 and action[4]<=2
                n-=1;assert n>=3
        assert all(a[0]<=b[0] for a,b in zip(r['detail'],r['detail'][1:]))
    print('200 action traces reproduce original metrics and pass FIFO, triggers, setup, hold, capacity tests')
if __name__=='__main__':
    qa()
    main=compare()
    stress={str(p):compare(p,seeds=range(2000,2200)) for p in [90,120,150,180]}
    result={'holdout':main,'stress':stress,'assumptions':{'base_tills':3,'maximum_tills':5,'setup_minutes':2,'hold_minutes':15,'queue_trigger':6,'wait_trigger_minutes':5,'service_mean_minutes':2,'rates_per_hour':[60,120,60,60],'seed_ranges':{'holdout':[1000,1499],'stress':[2000,2199]}}}
    with open('verified_results.json','w') as f:json.dump(result,f,indent=2)
    for p,r in main.items():print(p, r)
    for p,r in stress.items(): print('peak',p, 'mean late %', {k:round(v['mean_late_pct'],2) for k,v in r.items()})
