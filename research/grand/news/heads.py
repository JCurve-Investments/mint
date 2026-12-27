"""Corrected clock, novelty, confirmation and coin tags. No prices are read here."""
import pandas as pd,numpy as np,re
import scipy.sparse as sp
from sklearn.feature_extraction.text import CountVectorizer
x=pd.read_parquet('/tmp/e8/raw/grand_news/heads_raw.parquet');assert x.ts.max()<pd.Timestamp('2025-07-01')
x=x[x.source!='blockworks']
# stamps are Tehran wall clock: +3.5 h, +4.5 h while Iran kept summer time (ended for good Sept 2022)
dst=np.zeros(len(x),bool)
for a,b in(('2020-03-21','2020-09-21'),('2021-03-22','2021-09-22'),('2022-03-22','2022-09-22')): dst|=x.ts.between(a,b).values
x['t']=x.ts-pd.to_timedelta(np.where(dst,4.5,3.5),unit='h')
x=x.sort_values('t',kind='stable').drop_duplicates(['title','source']).reset_index(drop=True)
PR=r'(?i)price|crash|plung|plummet|tumbl|surg|soar|spik|skyrocket|liquidat|jump|\bdrops?\b|\bfalls?\b|slump|rall(?:y|ies)|rebound|dip\b|\bpump|\bdump|bull|bear|analy|predict|forecast|resistance|support level|\$\d|\d%|all-time high|\bath\b|outperform|gain|trad(?:er|ing)|chart|could|whale|best |top \d|presale|why |how |what |\?'
x['price']=x.title.str.contains(PR)
MK=r'(?i)bitcoin|\bbtc\b|crypto|\bfed\b|fomc|powell|inflation|\bcpi\b|\bsec\b|\betfs?\b|binance|coinbase|\bftx\b|tether|usdc|stablecoin|blackrock|microstrategy|grayscale|mt\.? ?gox|trump|tariff|china'
x['mkt']=x.title.str.contains(MK)
cv=CountVectorizer(binary=True,stop_words='english',token_pattern=r'(?u)\b\w[\w\.]*\w\b')
M=cv.fit_transform(x.title.fillna('')).astype(np.float32).tocsr();mon=x.t.dt.to_period('M');ms=sorted(mon.unique())
T=x.t.values.astype('datetime64[s]').astype('int64');src=pd.factorize(x.source)[0];n=len(x)
prev=np.zeros(n,np.float32);cf={c:np.full(n,-1,np.int64) for c in(.3,.4,.5)};nsrc={c:np.ones(n,int) for c in(.3,.4,.5)}
df=np.zeros(M.shape[1]);N=0;mi=mon.values
for k,m in enumerate(ms):
    ix=np.flatnonzero(mi==m)
    if k==0: N+=len(ix);df+=np.asarray(M[ix].sum(0)).ravel()   # first month bootstraps the word weights
    idf=np.log((1+N)/(1+df))+1
    X=M[max(0,np.searchsorted(T,T[ix[0]]-172800)):np.searchsorted(T,T[ix[-1]]+21600)];o=max(0,np.searchsorted(T,T[ix[0]]-172800))
    X=X@sp.diags(idf.astype(np.float32));nr=np.sqrt(X.multiply(X).sum(1)).A1;X=sp.diags(1/np.maximum(nr,1e-9))@X
    for ch in np.array_split(ix,max(1,len(ix)//2000)):
        S=(X[ch-o]@X.T).tocsr()
        for q,i in enumerate(ch):
            j=S.indices[S.indptr[q]:S.indptr[q+1]]+o;s=S.data[S.indptr[q]:S.indptr[q+1]];d=T[j]-T[i]
            p=(d<=0)&(d>=-172800)&(j<i)
            if p.any(): prev[i]=s[p].max()
            f=(j>i)&(d<=21600)&(src[j]!=src[i])
            for c in cf:
                g=f&(s>=c)
                if g.any(): cf[c][i]=T[j[g].min()];nsrc[c][i]=1+len(set(src[j[g]]))
    if k: N+=len(ix);df+=np.asarray(M[ix].sum(0)).ravel()
x['prev']=prev
for c in cf: x[f'conf{int(c*10)}']=cf[c];x[f'ns{int(c*10)}']=nsrc[c]
x.to_parquet('/tmp/e8/raw/grand_news/heads.parquet')
print(len(x),x[['price','mkt']].mean().to_dict());y=x[(x.prev<.4)&~x.price&x.mkt]
for c in(3,4,5):
    z=x[(x.prev<c/10)&~x.price&x.mkt];big=z[z[f'ns{c}']>=3];con=z[(z[f'conf{c}']>0)&(z[f'conf{c}']-z.t.values.astype('datetime64[s]').astype('int64')<=3600)]
    print(c,'first',len(z),'big',len(big),'days',big.t.dt.date.nunique(),'confirmed 60m',len(con),con.t.dt.date.nunique(),con.t.dt.year.value_counts().sort_index().to_dict())
for i in y[y.ns4>=3].sample(6,random_state=1).index:
    j=x[(x.t>=x.t[i])&(x.t<=x.t[i]+pd.Timedelta('2h'))];print('-',x.t[i],x.source[i],x.title[i][:90],x.ns4[i])
