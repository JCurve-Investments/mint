import numpy as np,pandas as pd,math
END=29188800  # 2025-07-01 in unix minutes
def btc():
    p=pd.read_parquet('/tmp/e8/raw/t3/btc1m.parquet');p=p[p.t<END].drop_duplicates('t').set_index('t').c
    s=p.reindex(range(int(p.index[0]),int(p.index[-1])+1)).ffill();assert s.index[-1]<END
    return s.index[0],np.log(s.values)
def pn(z): return .5*math.erfc(z/2**.5)
def clus(w,v,g):
    """weighted sum of v (weights already +1/N and -k/N), error clustered on g, separate mean per arm removed"""
    est=(w*v).sum();r=v.copy()
    for a in(w>0,w<0):
        if a.any(): r[a]-=(w[a]*v[a]).sum()/w[a].sum()
    s=pd.Series(w*r).groupby(np.asarray(g)).sum();G=len(s);return est,(G/(G-1)*(s**2).sum())**.5
def summ(est,se,n): 
    z=est/se;return dict(est=round(est*100,3),se=round(se*100,3),p=round(pn(z),4),lo=round((est-1.96*se)*100,3),hi=round((est+1.96*se)*100,3),n=int(n))
def match(N,C,keys,scale,days,k=5,same=()):
    """N, C dataframes with t (hours) and keys; returns k indices into C per N row (-1 none)"""
    out=np.full((len(N),k),-1);ct=C.t.values;Cv=C[keys].values;S=[C[s].values for s in same]
    for i,r in enumerate(N[['t']+keys+list(same)].itertuples(index=False)):
        a,b=np.searchsorted(ct,[r[0]-days*24,r[0]+days*24]);j=np.arange(a,b)
        for q,s in enumerate(S): j=j[s[j]==r[1+len(keys)+q]]
        if len(j)<k: continue
        d=(np.abs(Cv[j]-np.array(r[1:1+len(keys)],float))/scale).sum(1);out[i]=j[np.argpartition(d,k-1)[:k]]
    return out
def diff(N,C,m,col,wkN,wkC):
    ok=(m[:,0]>=0);n=ok.sum();cnt=np.bincount(m[ok].ravel(),minlength=len(C));u=cnt>0
    w=np.r_[np.full(n,1/n),-cnt[u]/cnt.sum()];v=np.r_[N[col].values[ok],C[col].values[u]];g=np.r_[wkN[ok],wkC[u]]
    e,s=clus(w,v,g);r=summ(e,s,n);nv=N[col].values[ok]
    e1,s1=clus(np.full(n,1/n),nv,wkN[ok]);r.update(news=round(e1*100,3),news_se=round(s1*100,3),none=round((e1-e)*100,3));return r
