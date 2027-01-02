"""The family's top row: sell the 7-day call two swings up at the bid, fifth of a share each day, held to the end. Hedged (daily, close) and as a covered call; fee .65 dollar a contract."""
import sys; sys.dont_write_bytecode=True; import numpy as np,pandas as pd
from scipy.special import ndtr as N
out={}
for m in('spy','qqq','iwm'):
    U=pd.read_parquet(f'/tmp/opt/{m}.U.ok'); U.index=pd.to_datetime(U.date); S=U.sort_index().close.astype(float); S=S[~S.index.duplicated()][:'2025-06-30']; X=[]
    for y in range(2011 if m=='qqq' else 2008,2026):
        d=pd.read_parquet(f'/tmp/optfull/{m}.{y}.ok'); d=d[d.date<='2025-06-30']; n=(d.expiration-d.date).dt.days; d=d[(n>=4)&(n<=10)].assign(n=n); d['g']=(d.n-7).abs(); d=d[d.g==d.groupby('date').g.transform('min')]; d['S']=d.date.map(S); d['mid']=(d.bid+d.ask)/2; k=['date','expiration','strike']; a=d[d.call&(d.ask>d.bid)].merge(d[~d.call],on=k,suffixes=('','p')); a['x']=(a.mid-a.midp).abs(); a=a.loc[a.groupby('date').x.idxmin()].set_index('date'); sd=(a.mid+a.midp)/a.S*1.2533        # straddle -> swing to the end
        c=d[d.call&(d.ask>d.bid)].copy(); c['sd']=c.date.map(sd); c['z']=np.log(c.strike/c.S)/c.sd; c['e']=(c.z-2).abs(); c=c[c.e<.35]; c=c.loc[c.groupby('date').e.idxmin()]; X.append(c)
    X=pd.concat(X); ix=S.index; s=S.values; r=[]
    for q in X.itertuples():
        i=ix.get_loc(q.date); j=ix.searchsorted(q.expiration,side='right')-1
        if q.expiration>ix[-1] or j<=i: continue
        K=float(q.strike); pay=max(s[j]-K,0); h=0.; L=j-i
        for t in range(i,j): v=q.sd*((j-t)/L)**.5; h+=N(np.log(s[t]/K)/v+v/2)*(s[t+1]-s[t])
        r.append((q.date,q.bid,1e4*(q.bid-.0065-pay)/s[i]/L*252/100,1e4*(q.bid-.0065-pay+h)/s[i]/L*252/100,pay>0))
    out[m]=pd.DataFrame(r,columns='d bid raw hedged hit'.split()).set_index('d')
for a,b in(('2008','2016-12-31'),('2017','2025-06-30')):
    for c in('raw','hedged'):
        D=pd.DataFrame({m:o[c] for m,o in out.items()})[a:b]; p=D.mean(axis=1).dropna(); B=[p.values[i:i+63].mean() for i in range(0,len(p),63)]; print(a,c,'pooled %+.2f (%.2f) points a year on a full share'%(p.mean(),np.std(B)/len(B)**.5),D.mean().round(2).to_dict(),'worst 63 days %.2f'%min(B))
    print('   middle bid, dollars',{m:round(float(o.bid[a:b].median()),3) for m,o in out.items()},'ends in the money',{m:round(float(o.hit[a:b].mean()),3) for m,o in out.items()})
