"""Devil's advocate, D1: dips in 189 new shares, own code from the PREREG rule."""
import json, numpy as np, pandas as pd
rng=np.random.default_rng(5); y=pd.read_parquet('/tmp/e8/raw/dips_income/yahoo.parquet'); O={}; O['kinds']=y.groupby(['kind','role']).m.nunique().astype(int).reset_index().astype(str).values.tolist(); O['last date']=str(y.date.max())
def blk(d,L=63,B=4000):
    d=np.asarray(d); n=len(d); c=np.r_[0,np.cumsum(np.r_[d,d[:L]])]; s=rng.integers(0,n,(B,n//L)); return round(float(25200*((c[s+L]-c[s]).sum(1)/(n//L*L)).std()),2)
T=lambda d:[round(float(25200*np.mean(d)),2),blk(d)]
def run(z,start='1990-01-01',k=5,H=5,cost=.0005,late=0,fill='open',mn=20,sub=None,full=False):
    z=z[z.c>0]; P=lambda q:z.assign(q=q).pivot_table(index='date',columns='m',values='q',aggfunc='last')
    C=P(z.adj); Op=P(np.where(z.o>0,z.o,z.c)*z.adj/z.c); keep=C.notna().sum(axis=1)>=mn; C,Op=C[keep],Op[keep]
    if sub is not None: C,Op=C[sub],Op[sub]
    l=np.log(C); r=l.diff().clip(-.5,.5); s=r.rolling(60,min_periods=40).std(); f=(l-l.shift(k))/(s*k**.5); ma=C.rolling(200).mean(); up=(C>ma)&f.notna(); sig=(up&(f<-1)).values
    age=np.full(sig.shape[1],99); w=np.zeros(sig.shape)
    for t in range(len(sig)): age=np.where(sig[t],0,age+1); w[t]=age<H
    n=(ma.notna()&f.notna()).sum(axis=1).clip(lower=mn)
    if fill=='open': ret=(Op.shift(-2)/Op.shift(-1)-1)
    else: ret=(C.shift(-1)/C-1) if fill=='same' else (C.shift(-2)/C.shift(-1)-1)
    ret=ret.shift(-late).clip(-.5,.5).fillna(0).values; w=np.where(np.isfinite(ret),w,0); U=up.values*1.; d=lambda a:np.abs(np.diff(a,axis=0,prepend=0)).sum(1)
    nn=n.values; k0=C.index>=start; dip=((w*ret).sum(1)-cost*d(w))/nn; hold=((U*ret).sum(1)-cost*d(U))/nn; m1=w.sum(1)/nn; m2=U.sum(1)/nn; sh=m1[k0].mean()/m2[k0].mean()
    ix=C.index[k0]; D1=pd.Series(dip-sh*hold,C.index)[k0]
    out=dict(shares=C.shape[1],money=round(float(m1[k0].mean()),3),D1=T(D1),s2018=T(D1['2018':]) if start<'2018' else None)
    if full:
        same=np.where(m2>0,hold/np.where(m2>0,m2,1)*m1,0); D2=pd.Series(dip-same,C.index)[k0]; x,b=pd.Series(dip,C.index)[k0],pd.Series(hold,C.index)[k0]
        al=np.polyfit(b,x,1); out|=dict(same_money_same_day=T(D2),same_day_2018=T(D2['2018':]),beta_adjusted=T(x-al[0]*b),beta=round(float(al[0]),3),constant_share=round(float(sh),3),dip_risk=[round(float(x.std()*1587),2),round(float(sh*b.std()*1587),2)],periods={p:T(D1[p.split('-')[0]:p.split('-')[1]]) for p in ('1990-1998','1999-2009','2010-2017','2018-2025')})
        ent=sig&~np.r_[np.zeros((1,sig.shape[1]),bool),sig[:-1]]; ne=int(ent[k0].sum()); out|=dict(entries=ne,excess_per_dip_pct=round(float((D1*nn[k0]).sum()/ne*100),3)); out['break_even: one dip in this many ends 50 points worse']=round(.5/float((D1*nn[k0]).sum()/ne))
        W=pd.DataFrame((w*ret-U*ret*sh)[k0],ix); mm=W.mean(); out['share of shares with positive excess']=round(float((mm>0).mean()),2); out['effective number of independent shares']=round(float((W.std()**2).sum()/ (W.sum(axis=1).std()**2)),2)
        yr=D1.groupby(D1.index.year).sum()*100; out['years positive']=f"{int((yr>0).sum())} of {len(yr)}"
    return out
S=y[y.kind=='share']; O['main']=run(S,full=True); O['next close']=run(S,fill='next')['D1']; O['same close']=run(S,fill='same')['D1']; O['late']=run(S,late=1)['D1']; O['costs x2']=run(S,cost=.001)['D1']
# hindsight in membership: shares listed early against late, and best against worst later record
first=S.groupby('m').date.min(); O['only shares already trading before 1990']=run(S[S.m.isin(first[first<'1990'].index)],full=False)
I=y[y.kind!='share']; 
for kd,g in I.groupby('kind'):
    try: O['no survivors problem: '+kd]=run(g,start='2001-01-01',mn=3,cost=.0003 if 'ind' in kd else .0005)
    except Exception as e: O[kd]=repr(e)[:80]
tot=S.sort_values('date').groupby('m').agg(a=('adj','first'),b=('adj','last'),d0=('date','min'),d1=('date','max')); g=np.log(tot.b/tot.a)/((tot.d1-tot.d0).dt.days/365); O['yearly growth of the 189, median; share that ended before 2025']=[round(float(g.median()),3),int((tot.d1<'2025-06-01').sum())]
hi=g[g>g.median()].index; O['better half, worse half by later growth']=[run(S[S.m.isin(hi)])['D1'],run(S[~S.m.isin(hi)])['D1']]
print(json.dumps(O,indent=0,default=str))
