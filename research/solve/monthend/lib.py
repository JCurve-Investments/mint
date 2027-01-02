import sys; sys.dont_write_bytecode=True
import numpy as np,pandas as pd,json,warnings; warnings.filterwarnings('ignore')
D='/tmp/me_dl/'; END='2025-06-30'; H='/home/user/mint/research/solve/monthend/'
def fred(s):
    x=pd.read_csv(D+s+'.csv',index_col=0,parse_dates=True,na_values='.').iloc[:,0]; return x[:END]/100
def yahoo(t,d=D):
    j=json.load(open(d+f'y_{t}.json'))['chart']['result'][0]; i=pd.to_datetime(j['timestamp'],unit='s').tz_localize('UTC').tz_convert('America/New_York').normalize().tz_localize(None)
    q=j['indicators']['quote'][0]; o=pd.DataFrame(dict(open=q['open'],close=q['close'],high=q['high'],low=q['low'],vol=q['volume'],adj=j['indicators']['adjclose'][0]['adjclose']),i); dv=pd.Series({pd.Timestamp(v['date'],unit='s').normalize():v['amount'] for v in j.get('events',{}).get('dividends',{}).values()},dtype=float)
    o=o[~o.index.duplicated()][:END].dropna(subset=['close']); o['div']=dv.reindex(o.index).fillna(0); return o
TB=fred('DTB3').dropna(); TB=365*TB/(360-91*TB)
def bill(ix):
    """T-bill return over each step, rate known the day before"""
    g=pd.Series(ix,ix).diff().dt.days; return (TB.reindex(TB.index.union(ix)).ffill().reindex(ix).shift(1)*g/365)
def price(c,y,t):
    """clean-plus-accrued price of bond, coupon c half-yearly, time left t years (last coupon at t)"""
    n=np.ceil(np.round(t*2,9)).astype(int); out=np.zeros(len(c)); v=(1+y/2)
    for k in range(int(n.max())):
        s=t-k/2; ok=s>1e-9; out+=np.where(ok,c/2*v**(-2*s),0)
    return out+v**(-2*t)
def parbond(y,T):
    """total return of holding yesterday's par bond, CMT yields"""
    y=y.dropna(); g=y.index.to_series().diff().dt.days.values/365.; c=y.shift(1).values; r=np.full(len(y),np.nan); ok=g>0; ok&=~np.isnan(c)
    t=T-g[ok]; r[ok]=price(c[ok],y.values[ok],t)-1; r[(g*365)>6]=np.nan
    return pd.Series(r,y.index)
def gsw():
    x=pd.read_csv(D+'gsw.csv',index_col=0,parse_dates=True,na_values=['NA','-999.99'],low_memory=False); return x[['BETA0','BETA1','BETA2','BETA3','TAU1','TAU2']].astype(float)[:END]
def zero(P,t):
    """continuous zero yield at t (array) for each row of P -> matrix"""
    b0,b1,b2,b3,t1,t2=[P[c].values[:,None] for c in P]; a=t[None,:]/t1; h=(1-np.exp(-a))/a; z=b0+b1*h+b2*(h-np.exp(-a)); q=t[None,:]/np.where(t2>0,t2,1); hh=(1-np.exp(-q))/q; return (z+np.where(t2>0,np.nan_to_num(b3)*(hh-np.exp(-q)),0))/100
def gswbond(P,T,lo):
    P=P.dropna(subset=['BETA0','TAU1'])[lo:]; P=P.assign(BETA3=P.BETA3.fillna(0),TAU2=P.TAU2.fillna(-1)).clip(lower=-1e6); k=np.arange(1,2*T+1)/2.; d=np.exp(-zero(P,k)*k); c=2*(1-d[:,-1])/d.sum(1)     # par coupon
    g=P.index.to_series().diff().dt.days.values; r=np.full(len(P),np.nan)
    for gg in np.unique(g[~np.isnan(g)]):
        if gg>6: continue
        i=np.flatnonzero(g==gg); t=k-gg/365; q=np.exp(-zero(P.iloc[i],t)*t); r[i]=(c[i-1]/2)*q.sum(1)+q[:,-1]-1
    return pd.Series(r,P.index),pd.Series(c,P.index)
def pos(ix):
    """sessions to month end: 0 = last session of its month"""
    s=pd.Series(1,ix); m=ix.to_period('M'); n=s.groupby(m).transform('sum'); k=s.groupby(m).cumcount(); p=(n-1-k); p[(m==m[-1])]=p[m==m[-1]]; return p
def months(x,lag=0,w=3,minday=15):
    """sum over the window of w sessions ending lag sessions before the month end; x = daily excess return"""
    x=x.dropna(); p=pos(x.index); m=x.index.to_period('M'); n=p.groupby(m).transform('max')+1
    if lag+w<=15: return x[(p>=lag)&(p<lag+w)&(n>=minday)].groupby(m[(p>=lag)&(p<lag+w)&(n>=minday)]).sum()
def vol(x): return (x.ewm(halflife=60,min_periods=40).std()*252**.5).shift(5)
def reward(m,B=4000,seed=1):
    """yearly reward and its error by drawing whole years"""
    m=m.dropna(); s=m.mean()/m.std()*12**.5; y=[g.values for _,g in m.groupby(m.index.year)]; n=len(y); r=np.random.default_rng(seed); z=[]
    for _ in range(B): q=np.concatenate([y[i] for i in r.integers(0,n,n)]); z.append(q.mean()/q.std()*12**.5)
    return s,np.std(z)
