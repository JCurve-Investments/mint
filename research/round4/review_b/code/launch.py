# Claim 1: rebuild and attacks. Everything from the archive files fetched by fetch.py.
import json,numpy as np,pandas as pd,sys
R='/tmp/e8/raw/r4_review_b/'; O='/home/user/mint/research/round4/review_b/out/'; CUT=pd.Timestamp('2025-07-01'); DAY=pd.Timedelta(days=1)
h=pd.read_parquet(R+'h1.parquet'); d=pd.read_parquet(R+'d1.parquet'); f=pd.read_parquet(R+'fund.parquet'); assert max(h.t.max(),d.t.max(),f.t.max())<CUT
BAD={'BTCDOMUSDT','DEFIUSDT','FOOTBALLUSDT','BLUEBIRDUSDT','USDCUSDT','BUSDUSDT','TUSDUSDT','FDUSDUSDT','PAXGUSDT','XAUTUSDT','XAUUSDT','BTCSTUSDT','ALLUSDT','USTCUSDT'}
BAD-={'BTCSTUSDT','USTCUSDT'}   # ordinary coins
U=json.load(open(R+'univ.json')); last={s:m[-1] for s,m,_ in U if m}
h=h[(h.qv>0)&~h.s.isin(BAD)]; first=h.groupby('s').t.min(); D0=first.dt.normalize()
d=d[~d.s.isin(BAD)&(d.qv>0)]; C=d.pivot(index='t',columns='s',values='c'); QV=d.pivot(index='t',columns='s',values='qv'); C=C.reindex(pd.date_range(C.index[0],C.index[-1])); QV=QV.reindex(C.index)
f=f[~f.s.isin(BAD)].copy(); f['day']=(f.t-pd.Timedelta(hours=1)).dt.normalize()  # payment at 00:00 belongs to the day that ends then
F=f.groupby(['day','s']).f.sum().unstack().reindex(C.index).fillna(0).reindex(columns=C.columns).fillna(0)
age=pd.DataFrame({s:(C.index-D0[s]).days for s in C.columns},index=C.index)
ret=C.pct_change(fill_method=None); ret=ret.where(C.notna()&C.shift().notna())
old=(age.shift()>365); g=ret.where(old); cap=g.clip(upper=3); BK=cap.mean(axis=1); BF=F.where(old&ret.notna()).mean(axis=1).fillna(0)
RB=ret['BTCUSDT'];FB=F['BTCUSDT']
def leg(s,a,b):
    """units short from close of day a to close of day b (age); returns price profit, funding received, days, exit"""
    i=D0[s]+a*DAY; e=min(D0[s]+b*DAY,CUT-DAY); p=C[s][i:e].dropna()
    if len(p)<2 or p.index[0]!=i: return None
    x=p.index[-1]; w=(C[s][i:x].ffill()/p.iloc[0]); fr=(F[s][i:x]*w.shift().fillna(1)).iloc[1:]   # funding on the notional at the previous close
    return -(p.iloc[-1]/p.iloc[0]-1), fr.sum(), (x-i).days, i, x, w.max()-1
def hedge(i,x,r,fu): # buy and hold one dollar, funding paid
    w=(1+r[i+DAY:x].fillna(0)).cumprod(); return w.iloc[-1]-1, -(fu[i+DAY:x]*w.shift().fillna(1)).sum()
def book(a=2,b=30,lo='2020-02-01',hi='2025-06-01',shift=0):
    o=[]
    for s in D0.index:
        if s=='BTCUSDT' or not (pd.Timestamp(lo)<=D0[s]<pd.Timestamp(hi)): continue
        z=leg(s,a+shift,b+shift)
        if z is None: o.append(dict(s=s,d0=D0[s],miss=1)); continue
        p,fr,n,i,x,mx=z; hb,fb=hedge(i,x,RB,FB); hk,fk=hedge(i,x,BK,BF)
        o.append(dict(s=s,d0=D0[s],i=i,x=x,n=n,p=p,fr=fr,hb=hb,fb=fb,hk=hk,fk=fk,mx=mx,dead=last[s]<'2025-06',deadnow=last[s]<'2026-11'))
    o=pd.DataFrame(o); o['btc']=o.p+o.fr+o.hb+o.fb-.004; o['alt']=o.p+o.fr+o.hk+o.fk-.006; o['m']=o.d0.dt.to_period('M'); return o
def cl(x,g):
    x=x.dropna(); g=g[x.index]; m=x.mean(); e=(x-m).groupby(g).sum(); G=len(e); return 100*m,100*np.sqrt((e**2).sum()*G/max(G-1,1))/len(x),len(x)
def sh(t): return '%.1f (%.1f) n=%d'%t
if __name__=='__main__':
    B=book(); B.to_parquet(R+'ev.parquet'); print('listed',len(B),'without prices on day 2',int(B.get('miss',pd.Series(dtype=float)).notna().sum()),B[B.get('miss').notna()].s.tolist() if 'miss' in B else '')
    B=B[B.p.notna()]; n=B.d0>='2023'
    print('MAIN since 2023 vs BTC',sh(cl(B.btc[n],B.m)),'| alt',sh(cl(B.alt[n],B.m)),'| all BTC',sh(cl(B.btc,B.m)),'alt',sh(cl(B.alt,B.m)),'| design20-22',sh(cl(B.btc[~n],B.m)),sh(cl(B.alt[~n],B.m)))
    for k in ('p','fr','hb','fb','hk','fk'): print(k,'%.1f all %.1f since23'%(100*B[k].mean(),100*B[k][n].mean()),end=' | ')
    print(); y=B.d0.dt.year; print('by year btc',{int(k):sh(cl(B.btc[y==k],B.m)) for k in sorted(set(y))}); print('by year alt',{int(k):sh(cl(B.alt[y==k],B.m)) for k in sorted(set(y))})
    print('dead now',sh(cl(B.alt[B.deadnow],B.m)),'alive',sh(cl(B.alt[~B.deadnow],B.m)),'stopped inside window',int((B.n<28).sum()))
    print('median btc/alt',100*B.btc[n].median(),100*B.alt.median(),'won',(B.btc[n]>0).mean(),(B.alt>0).mean(),'worst',B.nsmallest(6,'btc')[['s','d0','btc','alt','fr','mx']].round(2).to_string())
    print('worst since 2023',B[n].nsmallest(5,'btc')[['s','d0','btc','fr','mx']].round(2).to_string())
    print('funding received by short: q',(100*B.fr[n]).quantile([0,.01,.05,.25,.5,.75,1]).round(1).tolist(),'share negative',(B.fr[n]<0).mean())
    print('trimmed: drop best5% and worst5%',100*B.alt[(B.alt>B.alt.quantile(.05))&(B.alt<B.alt.quantile(.95))].mean())
    for a,b in [(1,29),(1,30),(2,30),(3,31),(3,30),(5,33),(7,35),(2,9),(2,16),(2,23),(2,44),(2,60),(10,30),(0,28)]:
        q=book(a,b); q=q[q.p.notna()]; m=q.d0>='2023'; print('window',a,b,'since23 btc',sh(cl(q.btc[m],q.m)),'alt',sh(cl(q.alt[m],q.m)),'all alt',sh(cl(q.alt,q.m)))
    for k in (28,56,84,112,140,170,250): q=book(2,30,shift=k); q=q[q.p.notna()]; m=q.d0>='2023'; print('same coins later by',k,'since23 btc',sh(cl(q.btc[m],q.m)),'alt',sh(cl(q.alt[m],q.m)),'all alt',sh(cl(q.alt,q.m)))
    # 2024-25 alt decline: months of the basket against BTC
    v=B.hk-B.hb; print('basket fell against BTC',sh(cl(B.btc[n&(v<0)],B.m)),'alt-hedged',sh(cl(B.alt[n&(v<0)],B.m)),'| basket beat BTC',sh(cl(B.btc[n&(v>=0)],B.m)),'alt-hedged',sh(cl(B.alt[n&(v>=0)],B.m)))
