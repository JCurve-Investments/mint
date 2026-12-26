"""Random times run through N1 as if they were stories (should give nothing), then every number into results.json."""
import sys;sys.path.insert(0,"/home/user/w/r/research/grand/news")
from t1 import *
T0,l=btc();px=Px(T0,l);S=stories();B=ban(px,S.m.values);k=np.unique(px.ok(S.m.values));K=px.controls(k,B);r=[]
for s in range(12):
    q=np.sort(K[np.arange(len(k)),np.random.default_rng(s).integers(0,20,len(k))]);a=n1(px,q,px.controls(q,B,seed=s+1));r.append((a['before'],a['after'],a['diff'],a['p']))
r=np.array(r);print(r.mean(0).round(3),r.std(0).round(3))
J=lambda f:json.load(open(f));t2=J('t2.json');t1=J('t1.json');t4=J('t4.json')
z=dict(confirmatory=dict(N1_late_publication=t1['tests']['N1_main'],N2_coins_untouched_24h=t2['untouched_z30_24h'],N3_bitcoin_repair=t1['tests']['N3_like4_1440']),
 random_times_through_N1=dict(before=r[:,0].mean(),after=r[:,1].mean(),diff=r[:,2].mean(),diff_sd=r[:,2].std(),passes=int((r[:,3]<.05).sum()),runs=12),
 clock=dict(tehran_hours=3.5,summer_2020_2022_hours=4.5,cpi_first_burst_minutes_after_release_summer2022=[285,330],cpi_first_burst_other=[210,225],early_after_fix='5 of 170 known-event headlines, 1 a real violation (Blockworks, dropped)',headlines=len(h)),
 N1_and_N3_all=t1['tests'],leak_maps=t1['maps'],N2_all=t2,N2_before_amendment1=J('t2_v1.json'),more=J('t3.json'),after_the_fact=t4,made_up=dict(N2=J('sim_t2.json'),N1_N3=J('sim_t1.json')))
def rd(o): return {a:rd(b) for a,b in o.items()} if isinstance(o,dict) else [rd(b) for b in o] if isinstance(o,list) else (round(o,4) if isinstance(o,float) else o)
json.dump(rd(z),open('/home/user/w/r/research/grand/news/results.json','w'),indent=0,default=float)
