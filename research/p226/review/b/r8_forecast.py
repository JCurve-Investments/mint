"""Reviewer b: own check of the volatility capability claims (GVZ on gold, DVOL on Bitcoin), gold momentum, ANT-GAP sizing."""
import glob,numpy as np,pandas as pd
from scipy import stats as st
RAW='/tmp/e8/raw';P=pd.read_parquet(f'{RAW}/t3/px.parquet')
def rd(f):
    d=pd.read_csv(f);c=[x for x in d.columns if x.lower() in('close','v','value','gvzcls','adj close','c')] or [d.columns[-1]];d=d.rename(columns={d.columns[0]:'date',c[0]:'v'});print(f,d.head(2).to_dict('records'));return pd.to_numeric(d.set_index(pd.to_datetime(d.date)).v,errors='coerce').dropna()[:'2025-06-30']
def har(r,iv,h,nm,ppy,start):
    r=r[r!=0] if nm=='gold' else r;v=(r**2).clip(lower=1e-7);X=pd.DataFrame({k:np.log(v.rolling(n).mean()) for k,n in(('d',2),('w',5),('m',22),('q',66))});X['ew']=np.log(v.ewm(halflife=20).mean());y=v.rolling(h).mean().shift(-h);iv=np.log((iv/100)**2/ppy).reindex(X.index,method='ffill',limit=5);iv=iv.shift(1) # one day late
    D=X.assign(iv=iv,y=y).dropna();ds=[];out=[]
    for yv in sorted(set(D.index.year)):
        tr=D[D.index<pd.Timestamp(yv,1,1)][:-h];te=D[D.index.year==yv]
        if len(tr)<350 or not len(te): continue
        L=[]
        for c in (list(X),list(X)+['iv']):
            A=np.c_[np.ones(len(tr)),tr[c]];b=np.linalg.lstsq(A,np.log(tr.y),rcond=None)[0];s=(tr.y/np.exp(A@b)).mean();f=s*np.exp(np.c_[np.ones(len(te)),te[c]]@b);q=te.y/f;L.append(q-np.log(q)-1)
        out.append(L[0]-L[1])
    d=pd.concat(out);n=len(d);k=n//60;bl=d.values[:k*60].reshape(k,60).mean(1);print(nm,'h',h,'loss gain %.4f se %.4f p %.4f n %d'%(d.mean(),bl.std(ddof=1)/k**.5,st.norm.sf(d.mean()/(bl.std(ddof=1)/k**.5)),n),d.groupby(pd.cut(d.index.year,[2000,2012,2016,2020,2022,2025])).mean().round(4).tolist())
f=glob.glob(f'{RAW}/v2/iv_GVZ*')+glob.glob(f'{RAW}/**/*GVZ*',recursive=True);print(f[:4]);gv=rd(f[0])
for h in(1,5): har(P.gold[P.index>='2008-01-01'].fillna(0),gv,h,'gold',252,None)
dv=glob.glob('/home/user/wt/ll06yn/research/timemachine/data/store/*dvol*');print(dv[:8])
for q in dv:
    try:
        d=pd.read_csv(q) if q.endswith('csv') else pd.read_parquet(q);print(q,d.shape,list(d.columns)[:8],d.head(2).to_string())
    except Exception as e: print(q,str(e)[:80])
g=P.gold[P.gold!=0].dropna();l=np.log1p(g)
for n in(21,63):
    m=l.rolling(n).sum();x=m[::21];y=l.rolling(21).sum().shift(-21)[::21];a=pd.concat([x,y],axis=1).dropna();r=st.spearmanr(a.iloc[:,0],a.iloc[:,1]);print('gold past',n,'next 21 rank link',round(r[0],3),'se',round(len(a)**-.5,3),'n',len(a),'since',a.index[0].date())
d=pd.read_csv('/home/user/wt/ll06yn/research/timemachine/data/store/d_btc_dvol_1d.csv.gz');c=[x for x in d.columns if 'close' in x.lower()] or [d.columns[-1]];tc=d.columns[0];ti=pd.to_datetime(d[tc],unit='ms') if pd.api.types.is_numeric_dtype(d[tc]) and d[tc].iloc[0]>1e11 else pd.to_datetime(d[tc],utc=True).dt.tz_localize(None);dvv=pd.Series(pd.to_numeric(d[c[0]]).values,ti.dt.normalize()).sort_index()[:'2025-06-30']
for h in(1,5): har(P.btc.dropna(),dvv,h,'btc DVOL',365,None)
Y=pd.read_parquet(f'{RAW}/tech1/yahoo.parquet',filters=[('m','in',['GLD','GC=F'])]);print(Y.m.value_counts().to_dict())
for mk in Y.m.unique():
    q=Y[Y.m==mk];dc='date' if 'date' in q.columns else q.columns[0];q=q.set_index(pd.to_datetime(q[dc] if dc in q.columns else q.index)).sort_index();a_=np.log(q.adj).diff().dropna()[:'2025-06-30']
    for n in(21,63):
        res=[]
        for o in range(0,21,3): x=a_.rolling(n).sum()[o::21];y=a_.rolling(21).sum().shift(-21)[o::21];z=pd.concat([x,y],axis=1).dropna();res.append((st.spearmanr(z.iloc[:,0],z.iloc[:,1])[0],len(z)))
        print(mk,'past',n,'next 21, mean link over 7 offsets %.3f, se about %.3f'%(np.mean([r[0] for r in res]),res[0][1]**-.5),a_.index[0].date())
