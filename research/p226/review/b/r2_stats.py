"""Reviewer b, part 1b: p, Holm, FDR, shrinkage alternatives, bootstrap calibration on useless changes."""
import json,numpy as np,pandas as pd
from scipy import stats as st
J=pd.read_pickle('/tmp/work/revb/J.pkl');q=J[J.traded&J.gain.notna()].copy()
# multiplicity with p from my own numbers
o=q.p.sort_values();n=len(o);h=np.minimum(1,np.maximum.accumulate(o.values*(n-np.arange(n))));f=np.minimum.accumulate((o.values*n/np.arange(1,n+1))[::-1])[::-1]
print('n',n,'lowest p');print(pd.DataFrame(dict(p=o,holm=h,fdr=f,gain=q.gain[o.index],se=q.se[o.index],inside=q.inside[o.index],zone=q.zone[o.index].str[0])).head(14).round(4))
g,s=q.gain.values.astype(float),np.maximum(q.se.values.astype(float),.05);print('duplicate (gain,se) pairs',q.duplicated(['gain','se'],keep=False).sum(),q.index[q.duplicated(['gain','se'],keep=False)].tolist())
print('z',pd.Series(g/s).describe().round(2).to_dict())
mus=np.arange(-4,2.01,.05);taus=np.arange(.05,5,.05);X=np.linspace(-25,15,4001)
def fitN(g,s):
    b=(-1e9,)
    for m in mus:
        for t in taus: b=max(b,(st.norm.logpdf(g,m,np.sqrt(s*s+t*t)).sum(),m,t))
    return b
def fitT(g,s,df=5):
    b=(-1e9,)
    for m in mus[::2]:
        for t in taus[::2]:
            pr=st.t.pdf((X-m)/t,df)/t;b=max(b,(np.log((st.norm.pdf(g[:,None],X[None],s[:,None])*pr).sum(1)*(X[1]-X[0])).sum(),m,t))
    return b
print('theirs (t5 on marginal)',(-.65,.75));bn=fitN(g,s);bt=fitT(g,s);print('normal ML',bn,'t5 prior ML',bt)
def postN(g,s,m,t): v=1/(1/s**2+1/t**2);return (g/s**2+m/t**2)*v,v**.5
def postT(g,s,m,t,df=5):
    w=st.norm.pdf(g[:,None],X[None],s[:,None])*st.t.pdf((X-m)/t,df);w/=w.sum(1,keepdims=True);mu=w@X;return mu,np.sqrt(w@X**2-mu**2),(w*(X>0)).sum(1)
a,_=postN(g,s,bn[1],bn[2]);t,ts,tp=postT(g,s,bt[1],bt[2]);q['nrm'],q['tpost'],q['tpos']=a,t,tp
q['w']=1/(1+q.se**2/.75**2)
mult=q.real.apply(lambda r:r.get('over_twin') is not None)
for nm,k in(('multipliers/clue',mult),('streams/other',~mult)): print(nm,k.sum(),fitN(g[k.values],s[k.values])[1:],'median gain',q.gain[k].median())
print(q[q.zone.str[0].isin(['2','3'])].sort_values('shrunk',ascending=False)[['zone','gain','se','shrunk','shrunk_se','nrm','tpost','tpos','chance_positive','inside']].assign(zone=lambda d:d.zone.str[0]).round(2).to_string())
print('max |shrunk-theirs| normal',(q.shrunk-q.nrm).abs().max(),'t',(q.shrunk-q.tpost).abs().max());print((q.shrunk-q.tpost).abs().sort_values().tail(6))
q[['gain','se','shrunk','tpost','tpos','nrm']].rename(columns=dict(shrunk='old_shrunk',tpost='new_shrunk',tpos='new_chance_positive',nrm='normal_prior')).round(3).to_csv('/home/user/mint/research/p226/review/b/shrunk_replacement.csv')
# calibration
M=pd.read_parquet('/tmp/e8/raw/t3/best.parquet').fillna(0)['2015-07-20':'2025-06-30'].best
def eq(b,n): return 36500*(n.mean()/n.std()*b.std()-b.mean())
def bt_(b,n,L,B,g):
    N=len(b);k=N//L;X=np.c_[b,b*b,n,n*n];C=np.r_[np.zeros((1,4)),np.cumsum(X,0)];a=g.integers(0,N-L+1,(B,k));m=(C[a+L]-C[a]).sum(1)/(k*L);s=36500*(m[:,2]/np.sqrt(m[:,3]-m[:,2]**2)*np.sqrt(m[:,1]-m[:,0]**2)-m[:,0]);v=eq(b,n);c=s-s.mean();return (c>=v).mean(),v-np.quantile(c,.05)
g=np.random.default_rng(11);codes=g.choice(q.index[~q.inside],60,replace=False);res=[]
for c in codes:
    p=pd.read_parquet(f'/tmp/e8/raw/p226/{c}.parquet').r;w=q.real[c]['window'];p=p[w[0]:w[1]].dropna();b=M.reindex(p.index).fillna(0).values;d=p.values-b
    for _ in range(4): 
        n=b+d;n=n-(eq(b,n)/36500)*n.std()/b.std() # population gain zero
    N=len(b)
    for _ in range(20):
        i=[]
        while len(i)<N: a=g.integers(0,N);i+=[(a+x)%N for x in range(g.geometric(1/120))]
        i=np.array(i[:N]);P,hi=bt_(b[i],n[i],91,400,g);res.append((c,N,P<.05,hi<=0,P))
r=pd.DataFrame(res,columns='c N fa rej p'.split());print('zero-gain changes: false alarm p<.05',r.fa.mean(),'false "hi<=0"',r.rej.mean(),'n',len(r));print(r.groupby(pd.cut(r.N,[0,800,1500,2500,4000]))[['fa','rej']].agg(['mean','size']))
