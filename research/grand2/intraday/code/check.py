"""Second bookkeeping from other files: weights held at midnight x daily klines (own download), funding from the raw file. Also shuffled score, planted effect, and start-hour shift."""
import sys
from adapt import *
a,b_=sys.argv[1],sys.argv[2];ms=months(a,b_);T=mk(SG['Pmix_all'],'rank',1);R={}
o,W=run(ms,T,band=1.,keep=True)
d1=pd.read_csv(D+'d1/all.csv',header=None,usecols=[0,1,4+1]);d1.columns=['s','t','c'];d1=d1[~d1.s.str.contains('SETTLED')];d1['t']=pd.to_datetime(pd.to_numeric(d1.t),unit='ms');C=d1.pivot(index='t',columns='s',values='c');r=C.pct_change(fill_method=None)
f=pd.read_parquet(D+'fund/funding.parquet');f['d']=pd.to_datetime(f.ms-60000*30,unit='ms').dt.floor('D');F=f.pivot_table(index='d',columns='sym',values='rate',aggfunc='sum')
X=[]
for m,H in W:
    d=get(m);days=pd.to_datetime(d['ts']+300,unit='s').floor('D');h=pd.DataFrame(H,index=days,columns=d['syms']);w=h.groupby(level=0).mean();X.append(((w*r.reindex(index=w.index,columns=w.columns).fillna(0)).sum(1)-(w*F.reindex(index=w.index,columns=w.columns).fillna(0)).sum(1)))
x=pd.concat(X);g=o.g.groupby(o.index.floor('D')).sum();j=pd.concat([x,g],axis=1).dropna();R['engine gross %/yr']=float(g.mean()*36500);R['daily-file gross %/yr (mean daily weights, looks ahead a little)']=float(x.mean()*36500);R['correlation']=float(j.corr().iloc[0,1])
def shuf(m,d):
    rng=np.random.default_rng(int(m.replace('-','')));w=T(m,d);p=rng.permutation(w.shape[1]);return w[:,p]
def shufh(m,d):
    rng=np.random.default_rng(int(m.replace('-',''))+7);w=T(m,d).copy();K=len(w)
    for s in range(0,K,24): w[s:s+24]=w[s:s+24][:,rng.permutation(w.shape[1])]
    return w
for n,q in(('shuffled by month',shuf),('shuffled by day',shufh)):
    s=run(ms,q,band=1.);R[n]=dict(gross=stat(s,'g'),net=stat(s),expected_net_from_cost=-float(s.c.mean()*876000));sm=mrun(ms,q,band=1.);R[n+', resting orders']=dict(gross=stat(sm,'g'),net=stat(sm))
json.dump(R,open(OUT+f'controls_strategy_{a}_{b_}.json','w'),indent=1);print(json.dumps(R,indent=1))
