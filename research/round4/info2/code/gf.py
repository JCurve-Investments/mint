"""Registered questions G (GDPNow to shares) and F (Federal Register crypto documents to coin swings). Data end 30 June 2025."""
import glob,io,json,re,zipfile,numpy as np,pandas as pd
D='/tmp/e8/raw/';END=pd.Timestamp('2025-07-01');rng=np.random.default_rng(4);O={}
def blockerr(d,x,y):
    """slope of y on x with errors by 91-day blocks"""
    X=np.c_[x,np.ones(len(x))];A=np.linalg.inv(X.T@X);b=A@X.T@y;u=X*(y-X@b)[:,None];g=((d-d.min()).days//91).values
    S=np.array([u[g==k].sum(0) for k in np.unique(g)]);n=len(S);return b[0],(A@S.T@S@A*n/(n-1))[0,0]**.5,n
# G
g=pd.read_parquet(D+'r4_info/lib/gdpnow_archive.parquet');g['day']=pd.to_datetime(g.vintage);g=g.sort_values(['day','event_time']).drop_duplicates('day',keep='last');g=g[g.day<END]
g['chg']=g.groupby('event_time').value.diff(5);n1=g.groupby('event_time').value.transform('first');g['chg']=g.chg.fillna(g.value-n1);clue=g.set_index('day').chg
y=pd.read_parquet(D+'tech1/yahoo.parquet',columns=['date','m','adj','kind']);y=y[(y.kind=='other')&(y.adj>0)];y['date']=pd.to_datetime(y.date);y=y[y.date<END]
P=y.pivot_table(index='date',columns='m',values='adj');P=P[P.index.dayofweek<5];P=P[P['SPY'].notna()];r=np.log(P).diff();sd=r.rolling(60,min_periods=40).std().shift(1);z=(r/sd).clip(-8,8);b=z.mean(axis=1).where(z.notna().sum(axis=1)>=20)
ix=b.index;c=clue.reindex(ix.union(clue.index)).ffill().reindex(ix).shift(1)   # known the day after
f=b[::-1].rolling(5).sum()[::-1].shift(-1);q=pd.DataFrame(dict(c=c,f=f)).loc['2014-07-15':].iloc[::5].dropna()
x=(q.c/q.c.std()).clip(-4,4).values;s,e,n=blockerr(q.index,x,q.f.values);co=np.corrcoef(x,q.f)[0,1]
sh=[np.corrcoef(np.roll(x,k),q.f)[0,1] for k in rng.integers(10,len(x)-10,500)]
w=np.sign(q.c).values;m=(np.exp(P['SPY'].pipe(np.log).diff()[::-1].rolling(5).sum()[::-1].shift(-1).reindex(q.index))-1).values;pay=w*m-np.abs(np.diff(np.r_[0,w]))*.0005;yr=len(q)/50.4
O['G']=dict(weeks=len(q),blocks=n,corr=co,corr_err=e/s*co if s else None,t=s/e,share_of_shifted_copies_at_least=float(np.mean(np.array(sh)>=co)),spy_long_short_pct_a_year=float(pay.sum()/yr*100),spy_err=float(np.std(pay)*len(pay)**.5/yr*100),last=str(q.index.max().date()))
# F
def coin(fs):
    a=[]
    for z_ in sorted(fs):
        with zipfile.ZipFile(z_) as Z: d=pd.read_csv(Z.open(Z.namelist()[0]),header=None,usecols=[0,4])
        d=d[pd.to_numeric(d[0],errors='coerce').notna()].astype(float);d[0]=np.where(d[0]>1e14,d[0]/1000,d[0]);a.append(d)
    d=pd.concat(a);s=pd.Series(d[4].values,pd.to_datetime(d[0],unit='ms')).sort_index();return s[(s.index<END)]
S={'BTC':coin(glob.glob(D+'spot/BTCUSDT-1h-*.zip'))}
import os
for k in sorted(os.listdir(D+'coins')):
    fs=glob.glob(D+f'coins/{k}/*-1h-*.zip')
    if fs: S[k]=coin(fs)
R=pd.DataFrame({k:np.log(v[~v.index.duplicated()]).diff().pow(2).resample('1D').sum(min_count=20) for k,v in S.items()}).loc['2018-11-01':]
past=np.log(R.rolling(30,min_periods=25).mean());nxt=np.log(R[::-1].rolling(5).mean()[::-1].shift(-1));o=.5*(nxt-past).mean(axis=1)
fr=pd.read_parquet(D+'r4_info/lib/federal_register.parquet');fr=fr[fr.title.str.contains(r'crypto|virtual currenc|digital asset|bitcoin|stablecoin|blockchain',case=False,na=False)];days=pd.to_datetime(fr.release_time_utc.dt.tz_localize(None).dt.normalize()).unique()
q=o.loc['2019-01-01':].dropna();q=q[q.index.dayofweek<5];x=np.isin(q.index,days).astype(float);s,e,n=blockerr(q.index,x,q.values)
sh=[]
for k in rng.integers(20,len(x)-20,500): v=np.roll(x,k);sh.append(q.values[v>0].mean()-q.values[v==0].mean())
dir_=np.log(pd.DataFrame({k:v.resample('1D').last() for k,v in S.items()})).diff()[::-1].rolling(5).sum()[::-1].shift(-1).mean(axis=1).reindex(q.index)
s2,e2,_=blockerr(q.index[dir_.notna()],x[dir_.notna()],dir_.dropna().values)
O['F']=dict(coins=len(S),days=len(q),document_days=int(x.sum()),documents=len(fr),blocks=n,log_swing_difference=s,err=e,t=s/e,share_of_shifted_copies_at_least=float(np.mean(np.array(sh)>=s)),direction_5_days_pct=100*s2,direction_err=100*e2,last=str(q.index.max().date()))
from scipy.stats import norm
for k in O: O[k]['p_one_sided']=float(norm.sf(O[k]['t']))
json.dump(O,open('/home/user/mint/research/round4/info2/out/gf.json','w'),indent=1,default=float);print(json.dumps(O,indent=1,default=float))
