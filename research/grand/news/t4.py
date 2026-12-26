"""After the fact checks: does the 'movers' count sit at chance for random times; both coin halves together; what a decisive coin test needs."""
import sys;sys.path.insert(0,"/home/user/w/r/research/grand/news")
from t1 import *
import t2,coins as C
T0,l=btc();px=Px(T0,l);S=stories();B=ban(px,S.m.values);k=np.unique(px.ok(S.m.values));K=px.controls(k,B);o={}
W=((-120,0),(0,60),(10,60),(0,1440))
def top(k,C,a,b):return float((np.abs(px.l[k+b]-px.l[k+a])[:,None]>np.abs(px.l[C+b]-px.l[C+a])).all(1).mean()*100)
pl=[]
for s in range(10):
    q=np.sort(K[np.arange(len(k)),np.random.default_rng(s).integers(0,20,len(k))]);X=px.controls(q,B,seed=s+1);pl.append([top(q,X,a,b) for a,b in W])
pl=np.array(pl);o['movers']={f'{a}_{b}':dict(news=top(k,K,a,b),random_mean=float(pl[:,i].mean()),random_sd=float(pl[:,i].std())) for i,(a,b) in enumerate(W)};print(o['movers'])
# CPI: what is left 10 to 60 minutes after, with range, against own random times
P=C.panel();ev=pd.read_parquet('/tmp/e8/raw/grand_news/coin_ev30.parquet').drop(columns='t');M=np.log(P).diff().drop(columns='BTC').median(axis=1);ev=t2.prep(ev,P,M);ev['half']='all'
o['coins_all']={f'z30_{c}':t2.test(ev,'all',c) for c in('f24','f72')};o['coins_all']['real24']=t2.test(ev,'all','f24','real');o['coins_all']['reg24']=t2.reg(ev,'all')
n=ev[ev.nany>0];yr=pd.to_datetime(n.h,unit='h').dt.year;o['coin_events_by_year']={int(a):int(b) for a,b in yr.value_counts().sort_index().items()}
o['coin_abs24_pct']=float(n.f24.abs().mean()*100);o['coin_accuracy_needed']=.5+.15/o['coin_abs24_pct']
o['coin_hit_rate']=float((n.f24>0).mean()*100);e=o['coins_all']['z30_f24'];o['events_needed_for_80pct_power']=float(e['n']*(2.49*e['se']/.3)**2)
by={}
for a in sorted(yr.unique()):
    y=pd.to_datetime(ev.h,unit='h').dt.year==a
    if o['coin_events_by_year'][int(a)]>=80: by[int(a)]=t2.test(ev[y],'all')
o['coins_by_year']=by
print(json.dumps({a:b for a,b in o.items() if a!='movers'},default=float));json.dump(o,open('t4.json','w'),indent=1,default=float)
