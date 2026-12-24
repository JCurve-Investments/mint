"""Second bookkeeping. (1) cash ledger: buys and sells in units at 5m closes read straight from the panel, funding on units, nothing marked in between. (2) once-a-day version against separately downloaded daily klines."""
import sys,json
from adapt import *
a,b_=sys.argv[1],sys.argv[2];T=mk(SG['Pmix_all'],'rank',1);R={}
import pyarrow.parquet as pq
L=[];nn=0
for m in months(a,b_):
    o,W=run([m],T,band=1.,keep=True);H=W[0][1].astype(float);d=get(m);sy=list(d['syms'])
    p=pq.read_table(D+f'panel/{m}.parquet',columns=['ts','sym','close']).to_pandas().pivot(index='ts',columns='sym',values='close')[sy].astype(float).ffill()
    t=pd.to_datetime(d['ts']+300,unit='s');px=p.reindex(t).to_numpy()      # close of the bar that starts at the full hour
    q=H/px;dq=np.diff(np.vstack([np.zeros(len(sy)),q]),axis=0);cash=-np.nansum(dq*px);end=np.nansum(q[-1]*p.iloc[-1].to_numpy())
    f=pd.read_parquet(D+'fund/funding.parquet');f=f[f.sym.isin(sy)];ft=pd.to_datetime(f.ms,unit='ms').dt.round('5min');fu=0.
    for s,x,r in zip(f.sym,ft,f.rate):
        if x>t[0] and x<=t[-1]+pd.Timedelta('55min'):
            # units held through the stamp: decided one hour step earlier when the stamp is on the hour
            k=np.searchsorted(t.values,x.to_datetime64(),'left')-1;j=sy.index(s);pr=p[s].asof(x);z=q[k,j]*pr*r;fu-=z if z==z else 0.;nn+=z!=z
    L.append((m,(cash+end+fu)*100,float(o.g.sum()*100)))
x=pd.DataFrame(L,columns=['m','ledger','engine']);R['ledger vs engine, gross % summed']=[float(x.ledger.sum()),float(x.engine.sum())];R['largest month gap (points)']=float((x.ledger-x.engine).abs().max());R['months']=len(x);R['months without a number']=int(x.isna().any(axis=1).sum());R['funding stamps skipped for lack of a price']=int(nn)
T2=mk(SG['Pmix_all'],'top20',0);ms=months(a,b_);o,W=run(ms,T2,band=0.,every=24,keep=True)
d1=pd.read_csv(D+'d1/all.csv',header=None,usecols=[0,1,5]);d1.columns=['s','t','c'];d1=d1[~d1.s.str.contains('SETTLED')];d1['t']=pd.to_datetime(pd.to_numeric(d1.t),unit='ms');r=d1.pivot(index='t',columns='s',values='c').pct_change(fill_method=None)
X=[]
for m,H in W:
    d=get(m);t=pd.to_datetime(d['ts']+300,unit='s');h=pd.DataFrame(H,index=t,columns=d['syms']).iloc[np.where(t.hour==0)[0]];X.append((h*r.reindex(index=h.index,columns=h.columns).fillna(0)).sum(1))
x=pd.concat(X);g=o.gp.groupby(o.index.floor('D')).sum();j=pd.concat([x,g],axis=1).dropna();R['once a day: price % a year, daily files vs engine']=[float(x.mean()*36500),float(g.mean()*36500)];R['once a day: correlation']=float(j.corr().iloc[0,1])
json.dump(R,open(OUT+f'ledger_check_{a}_{b_}.json','w'),indent=1);print(json.dumps(R,indent=1))
