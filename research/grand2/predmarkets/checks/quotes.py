"""Check against recorded quotes: 1-minute candles around a fixed random draw of design signals of T-type trades (favourite taken at 50+), whether or not anyone traded next."""
import sys;sys.path.insert(0,__file__.rsplit('/',2)[0])
from lib import *
import api,os,json; api.GAP=.6
f=D+'candles/quotes_design.json'; t=cached('design'); z=t[(t.c>=50)&(t.ts.dt.year>=2022)&(t.hrs>.2)]; z=z.assign(d=z.ts.dt.floor('D')).sort_values('ts').drop_duplicates(['ticker','yes','d']).sample(150,random_state=11)
C=json.load(open(f)) if os.path.exists(f) else {}
for i,r in enumerate(z.itertuples()):
    k=f'{r.ticker}|{int(r.ts.timestamp())}'
    if k in C: continue
    e=int(r.ts.timestamp()); d=api.get(f'/historical/markets/{r.ticker}/candlesticks?start_ts={e-60}&end_ts={e+3600}&period_interval=1'); C[k]=[[c['end_period_ts'],c['yes_bid']['close'],c['yes_ask']['close']] for c in d.get('candlesticks') or []] if '_err' not in d else str(d['_err'])
    if i%20==0: json.dump(C,open(f,'w'))
json.dump(C,open(f,'w')); R=[]
for r in z.itertuples():
    e=int(r.ts.timestamp()); c=C.get(f'{r.ticker}|{e}')
    if not isinstance(c,list) or not c: continue
    n=[x for x in c if x[0]>e and x[1] is not None and x[2] is not None]
    if not n: continue
    b,a=float(n[0][1])*100,float(n[0][2])*100; ask=a if r.yes else 100-b; bid=b if r.yes else 100-a; R.append((r.c,ask,bid,100*r.win,(n[0][0]-e)))
R=pd.DataFrame(R,columns=['taken','ask','bid','won','wait']); ok=R[(R.ask<100)&(R.bid>0)]
print(len(z),'drawn',len(R),'with quotes',len(ok),'two-sided; spread mean %.1f median %.1f; ask one minute later less price taken: mean %.2f median %.2f; share within 1 cent %.2f'%((ok.ask-ok.bid).mean(),(ok.ask-ok.bid).median(),(ok.ask-ok.taken).mean(),(ok.ask-ok.taken).median(),((ok.ask-ok.taken).abs()<=1).mean()))
json.dump(dict(n=len(ok),spread_mean=float((ok.ask-ok.bid).mean()),spread_median=float((ok.ask-ok.bid).median()),slip_mean=float((ok.ask-ok.taken).mean()),within1=float(((ok.ask-ok.taken).abs()<=1).mean())),open(__file__.rsplit('/',2)[0]+'/out/quotes.json','w'))
