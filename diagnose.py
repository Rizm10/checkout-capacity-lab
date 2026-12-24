import sim,diagnostic_sim as ds,statistics as st,json
from collections import Counter
rows=[]
def avg(x): return round(st.mean(x),2)
for seed in range(200):
 data=sim.trace(seed); orig=sim.run(data); r=ds.run(data); assert all(r[k]==v for k,v in orig.items())
 peak=[(t,d) for t,d in data if 60<=t<120]
 largest=max(sum(t<=a<t+5 for a,d in data) for t,d in data)
 peak_service=sum(d for t,d in peak)
 breaches=[x for x in r['detail'] if x[2]>5]
 row=dict(seed=seed,fail=r['over5']>5,over5=r['over5'],peak_n=len(peak),peak_service=peak_service,
          peak_mean=avg([d for t,d in peak]),largest5=largest,maxq=r['maxq'],extra_minutes=r['extra_minutes'],
          breaches=len(breaches),on_peak=sum(60<=x[0]<120 for x in breaches),post_peak=sum(x[0]>=120 for x in breaches),
          ready3=sum(x[3]==3 for x in breaches),ready4=sum(x[3]==4 for x in breaches),ready5=sum(x[3]==5 for x in breaches),
          pending=sum(x[4]>x[3] for x in breaches),
          setup0=sim.run(data,setup=0)['over5'],fixed5=sim.run(data,'fixed5')['over5'])
 rows.append(row)
 if seed in [x['seed'] for x in rows if x['fail']] and r['over5']>10:
  print('CASE',seed,'over5',round(r['over5'],2),'peak arrivals',len(peak),'peak workload',round(peak_service,1),'extra minutes',round(r['extra_minutes'],1),'breaches',len(breaches), 'first/last',round(breaches[0][0],1),round(breaches[-1][0],1))
fail=[r for r in rows if r['fail']]; good=[r for r in rows if not r['fail']]
print('failure count',len(fail))
for k in ['peak_n','peak_service','peak_mean','largest5','maxq','extra_minutes','over5']:
 print(k,avg([r[k] for r in fail]),avg([r[k] for r in good]))
for k in ['breaches','on_peak','post_peak','ready3','ready4','ready5','pending']: print(k,sum(r[k] for r in fail))
print('fail days rescued if setup zero',sum(r['setup0']<=5 for r in fail))
print('fail days rescued fixed5',sum(r['fixed5']<=5 for r in fail))
worst=max(fail,key=lambda r:r['over5']); print('worst',worst)
r=ds.run(sim.trace(worst['seed']))
print('worst actions around peak',[(round(a[0],1),*a[1:]) for a in r['actions'] if 40<=a[0]<=150])
print('worst breached customers by arrival five-minute bin',dict(sorted(Counter(int(x[0]//5)*5 for x in r['detail'] if x[2]>5).items())))
with open('diagnostics.json','w') as f:json.dump(rows,f,indent=2)
