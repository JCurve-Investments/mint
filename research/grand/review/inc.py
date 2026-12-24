"""Own rebuild of the income book from PREREG.md, written before reading frontier/income.py."""
import numpy as np, pandas as pd
R='/tmp/e8/raw/'; END=pd.Timestamp('2025-07-01')
def load():
    f=pd.read_parquet(R+'income/funding.parquet'); f['ts']=pd.to_datetime(f.t,unit='s'); f=f[f.ts<END]
    # a stamp at 00:00 of day d+1 belongs to the close of day d
    f['date']=(f.ts-pd.Timedelta(seconds=60)).dt.normalize()
    F=f.pivot_table(index='date',columns='s',values='f',aggfunc='sum'); N=f.pivot_table(index='date',columns='s',values='f',aggfunc='count')
    p=pd.read_parquet(R+'income/perp.parquet'); c=pd.read_parquet(R+'income/coins.parquet')
    p=p[p.date<END]; c=c[c.date<END]
    ix=pd.date_range('2019-09-01','2025-06-30')
    P={k:p.pivot(index='date',columns='s',values=k).reindex(ix) for k in ['h','l','c','qv']}
    C={k:c.pivot(index='date',columns='s',values=k).reindex(ix) for k in ['h','l','c']}
    b=pd.read_csv(R+'t3/dtb3.csv',na_values='.',index_col=0,parse_dates=True).iloc[:,0].dropna()
    b=b[b.index<END].reindex(pd.date_range('2019-01-01','2025-06-30')).ffill().shift(1).reindex(ix)/100
    assert max(F.index.max(),p.date.max(),c.date.max())<END
    return F.reindex(ix),N.reindex(ix),P,C,b
def run(D,enter=.10,topn=30,outn=45,cap=.10,cost=.0015,lag=1,fh=1.,only=None,coinfrac=.75,gapmax=.05,exclude=None,trace=False,stale='carry'):
    F,N,P,C,b=D
    s=[x for x in P['c'].columns if x in C['c'].columns and x in F.columns]
    if only: s=[x for x in s if x in only]
    if exclude: s=[x for x in s if x not in exclude]
    p=P['c'][s];c=C['c'][s];qv=P['qv'][s];f=F[s]
    gap=(p/c-1)
    both=p.notna()&c.notna()&(p>0)&(c>0)
    med=qv.rolling(30,min_periods=30).median()
    ok=both&(gap.abs()<gapmax)
    rk=med.where(ok).rank(axis=1,ascending=False)
    fy=f.rolling(7,min_periods=7).sum()/7*365*fh
    rk,fy,ok=[x.shift(lag-1).values for x in (rk,fy,ok.astype(float))]
    ti=b.values
    # pnl of one unit: coin up, contract down, funding received; missing price -> last price carried, flagged
    pf,cf=p.ffill(),c.ffill()
    rs=(cf/cf.shift()-1).values; rp=(pf/pf.shift()-1).values
    fu=f.fillna(0).values*fh; miss=(~both).values
    T,K=p.shape; hold=np.zeros(K,bool); w=np.zeros(K); out=np.zeros(T);gr=np.zeros(T);n=np.zeros(T);parts=np.zeros((T,4));tr=[]
    for t in range(1,T):
        d=t-1   # decided at close d with data to d-(lag-1)
        with np.errstate(invalid='ignore'):
            r=rk[d];y=fy[d]
            ent=(r<=topn)&(y>enter)
            stay=hold&(r<=outn)&(y>=ti[d])
        h=ent|stay
        h&=~miss[d] | hold&miss[d]&False
        k=h.sum(); nw=np.where(h,min(1/k,cap) if k else 0,0.)*1.
        tc=np.abs(nw-w).sum()*coinfrac*cost
        x=np.where(h,nw*coinfrac*(np.nan_to_num(rs[t])-np.nan_to_num(rp[t])),0); g=np.where(h,nw*coinfrac*fu[t],0)
        bill=(1-nw.sum())*ti[t]/365
        out[t]=x.sum()+g.sum()-tc+bill; parts[t]=[x.sum(),g.sum(),-tc,bill]; n[t]=k
        if trace: 
            for j in np.flatnonzero(h): tr.append((p.index[t],s[j],nw[j],x[j],g[j],rs[t][j],rp[t][j],gap.values[t][j],miss[t][j]))
        hold=h; w=nw
    o=pd.Series(out,p.index)['2020':]
    if trace: return o,pd.DataFrame(parts,p.index,['basis','funding','cost','bill'])['2020':],pd.Series(n,p.index)['2020':],pd.DataFrame(tr,columns='date s w basis fund rs rp gap miss'.split())
    return o
def st(o,b=None):
    e=(1+o).cumprod(); y=len(o)/365.25; dd=(1-e/np.maximum(e.cummax(),1)).max()
    return dict(cagr=round(100*(e.iloc[-1]**(1/y)-1),2),dd=round(100*dd,2),worst=round(100*o.min(),2),yr={int(k):round(100*((1+v).prod()-1),1) for k,v in o.groupby(o.index.year)})
