"""Independent rebuild of predict P1 (hold) and the big-loss forecast: own trades, own held days, own models, from raw price files."""
import numpy as np,pandas as pd,sys
from scipy.stats import rankdata
R="/tmp/e8/raw/"; END=pd.Timestamp("2025-06-30")
FUT="ESF NQF CLF HGF HOF KCF LEF NGF SBF SIF ZBF ZCF ZNF ZSF ZWF 6AF 6BF 6EF 6JF CTF AXJO FTSE GDAXI GSPC HSI N225".split()
def cal(s): s=s.dropna(); return s.reindex(pd.date_range(s.index[0],END if s.index[-1]>=END-pd.Timedelta(days=5) else s.index[-1])).ffill()
def yh(s):
    d=pd.read_csv(R+f"b1/{s}.csv",index_col=0,parse_dates=True); d.columns=[c.lower() for c in d.columns]; d.index=pd.to_datetime(d.index).tz_localize(None).normalize(); return d[d.index<=END].close.astype(float)
def markets():
    M=[]; A=pd.read_parquet(R+"allcoins/coins.parquet"); A['date']=A.date.astype('datetime64[ns]'); assert A.date.max()<=END
    for s,a in A.groupby("s"):
        a=a.drop_duplicates("date").set_index("date").sort_index(); g=a.index.to_series().diff().dt.days.fillna(1).gt(3).cumsum()
        for q,u in a.groupby(g):
            u=u.reindex(pd.date_range(u.index[0],u.index[-1])).ffill()
            if len(u)>=260 and u.c.pct_change().abs().median()>.003: M.append((f"{s}.{q}","coin",u.c,u.qv,u.qv.rolling(30).median()>5e6,None))
    E=pd.read_csv(R+"etf22.csv",index_col=0,parse_dates=True)
    for s in E: q=E[s][:END].dropna(); M.append((s,"other",cal(q),None,None,q.index))
    for s in FUT:
        q=yh(s); q=q[q>0].dropna(); r=np.log(q).diff(); q=q[~((r.abs()>8*r.rolling(60).std().shift(1))&(r.shift(-1)*r<0)&(r.abs()>.05))]; M.append((s,"other",cal(q),None,None,q.index))
    return M
tb=pd.to_numeric(pd.read_csv(R+"t3/dtb3.csv",index_col=0,parse_dates=True).iloc[:,0],errors='coerce').ffill()/36500
def btc():
    sys.path.insert(0,'/tmp/work/devil2'); import skill_v1 as V; c=V.B.c.copy(); c.index=c.index.astype('datetime64[ns]'); return c
def build():
    H=[];T=[]
    M=markets(); bt=btc(); sp=[m for m in M if m[0]=='GSPC'][0][2]
    U={k:pd.DataFrame({m[0]:(m[2]>m[2].shift(30)).where(m[2].shift(30).notna()).astype(float) for m in M if m[1]==k}).mean(axis=1).rolling(5,min_periods=1).mean() for k in('coin','other')}
    for name,kind,c,v,liq,td in M:
        if kind=='coin' and name.startswith('BTCUSDT'): continue
        l=np.log(c); r=l.diff(); s=r.rolling(30,min_periods=25).std(); X=pd.DataFrame(index=c.index); X['vol']=np.log(s); X['vr']=np.log(s/r.rolling(365,min_periods=150).std())
        for n in (7,30,90,200): X[f'r{n}']=(l-l.shift(n))/(s*n**.5)
        X['a200']=(l-np.log(c.rolling(200,min_periods=150).mean()))/(s*14); X['hi']=(l-np.log(c.rolling(365,min_periods=150).max()))/(s*14); X['v']=np.log(v.rolling(7).mean()/v.rolling(90,min_periods=60).mean()) if v is not None else np.nan
        b=np.log(bt if kind=='coin' else sp).reindex(c.index).ffill(); X['bench']=(b-b.shift(90))/(b.diff().rolling(90,min_periods=60).std()*90**.5); X['grp']=U[kind].reindex(c.index)
        X=X.replace([np.inf,-np.inf],np.nan); L=l.values; S=s.values; on=((c>c.shift(30))&c.shift(30).notna()).values; n=len(L); XV=X.values
        cb=np.cumsum(tb.reindex(pd.date_range('1980-01-01',END)).ffill().reindex(c.index).fillna(0).values)
        nxt=np.arange(n)+1                                   # their fill: next calendar row
        istd=np.ones(n,bool) if td is None else c.index.isin(td); nt=np.full(n+1,n); 
        for i in range(n-1,-1,-1): nt[i]=i if istd[i] else nt[i+1]
        ntrue=np.array([nt[min(i+1,n)] for i in range(n)])   # honest fill: next row with a real close
        i=max(200,1); last=np.nan
        en=np.flatnonzero(on&~np.r_[False,on[:-1]]); ex=np.flatnonzero(~on&np.r_[False,on[:-1]])
        for i in en:
            j=ex[ex>i]
            if i<200 or not len(j) or i+1>=n: continue
            jx=j[0]; je=min(jx+1,n-1); y=(L[je]-L[i+1])/(S[i]*30**.5)
            if liq is None or liq.iloc[i]:
                T.append((name,kind,c.index[i],c.index[je],y,last,*XV[i]))
                pk=-9e9
                for t in range(i+1,jx):          # held, decision at close t
                    a=t+1; e=min(a+10,je); pk=max(pk,L[t]); a2=ntrue[t]; 
                    if e<=a or a>=n: continue
                    y1=(L[e]-L[a]-(cb[e]-cb[a]))/(S[t]*10**.5)
                    e2=min(a2+10,max(je,0)) if a2<n else -1; je2=ntrue[jx] if ntrue[jx]<n else n-1; e2=min(a2+10,je2)
                    y2=(L[e2]-L[a2]-(cb[e2]-cb[a2]))/(S[t]*10**.5) if a2<n and e2>a2 else np.nan
                    H.append((name,kind,c.index[t],c.index[e],y1,y2,istd[t],c.index[t].dayofweek,np.log(t-i+1.),(L[t]-L[i+1])/(S[t]*30**.5),(pk-L[t])/(S[t]*30**.5),last,*XV[t]))
            last=y
    cx=list(X.columns); return pd.DataFrame(H,columns=['m','kind','t','t1','y','yh','real','dow','age','open','give','last']+cx),pd.DataFrame(T,columns=['m','kind','t','t1','y','last']+cx)
RV=['vol','vr','r30','r90']; BASE=['vol','vr','r7','r30','r90','r200','a200','hi','v','bench','grp','last']
def walk(D,ycol,cols,pen,start,logit=None,logy=False):
    out=pd.Series(np.nan,D.index)
    for k,g in D.groupby('kind'):
        for Y in range(start[k],2026):
            a=pd.Timestamp(f'{Y}-01-01'); tr=g[(g.t1<a)&g[ycol].notna()]; te=g[(g.t>=a)&(g.t<pd.Timestamp(f'{Y+1}-01-01'))]
            if len(tr)<300 or not len(te): continue
            m=tr[cols].mean().fillna(0); s=tr[cols].std().replace(0,1).fillna(1); f=lambda d: ((d[cols]-m)/s).fillna(0).clip(-5,5).values
            A=f(tr); y=tr[ycol].clip(*tr[ycol].quantile([.01,.99])).values; w=np.linalg.solve(A.T@A+pen*np.eye(A.shape[1]),A.T@(y-y.mean())); out.loc[te.index]=f(te)@w
    return out
def link(D,p,q,y,B=1000,seed=0):
    d=pd.DataFrame(dict(p=p,q=q,y=y,g=D.kind+D.t.dt.year.astype(str),mo=D.t.dt.strftime('%Y%m')+D.kind)).dropna(); 
    for c in 'pqy': d[c]=d.groupby('g')[c].rank(pct=True)-.5-.5/d.groupby('g')[c].transform('size')
    r=lambda d: d[['p','q','y']].T.values@d[['p','q','y']].values
    P=np.array([r(x) for _,x in d.groupby(d.mo.str[:6])]); 
    def pc(S): 
        a=S[...,0,2]/np.sqrt(S[...,0,0]*S[...,2,2]);b=S[...,0,1]/np.sqrt(S[...,0,0]*S[...,1,1]);c=S[...,1,2]/np.sqrt(S[...,1,1]*S[...,2,2]);return (a-b*c)/np.sqrt((1-b*b)*(1-c*c)),a,c
    i=np.random.default_rng(seed).integers(0,len(P),(B,len(P))); v=pc(P.sum(0)); return dict(extra=round(v[0],4),se=round(pc(P[i].sum(1))[0].std(),4),full=round(v[1],4),rival=round(v[2],4),n=len(d))
if __name__=="__main__":
    H,T=build(); H.to_parquet('/tmp/work/devil2/H.parquet'); T.to_parquet('/tmp/work/devil2/T.parquet'); print(len(H),len(T),H.m.nunique(),H.t1.max())
