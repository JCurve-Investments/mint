"""An order that really stays in the book: a bid of 100 (or 20) at 2 cents is filled by everything that trades past it until close, not only by the first minute.
Variants: strict 99+ only, or also half / all of what prints at exactly 98 (queue). Pull = the remainder is cancelled one minute after the first fill."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pnl import *; import engine
A={}; first={}
for d,f,src in engine.names('all'):
    if d<'2024-06-01': 
        t=engine.load(f,src); 
        for k,v in t.groupby(t.ticker.astype(str)).ts.min().items(): first.setdefault(k,v)
        continue
    t=engine.load(f,src); t['ticker']=t.ticker.astype(str)
    for k,v in t.groupby('ticker').ts.min().items(): first.setdefault(k,v)
    t['buy']=(t.side.astype(str)=='yes'); t['c']=np.where(t.buy,t.yes,100-t.yes); t=t[(t.c>=98-1e-6)]; t=t[t.ts>=t.ticker.map(first)+pd.Timedelta('60s')]
    t['s99']=np.where(t.c>=99-1e-6,t.n,0.); t['s98']=np.where(t.c<99-1e-6,t.n,0.)
    t=t.sort_values('ts',kind='stable'); A[d]=t[['ticker','buy','ts','s99','s98']]
T=pd.concat(A.values(),ignore_index=True); M=markets()[['ticker','event','result','value','close']]; T=T.merge(M,on='ticker'); T=T[(T.ts<T.close)&T.ticker.map(named_ok)]; T['cat']=T.ticker.map(cat); T=T[~T.cat.isin(['Financials','Crypto'])].sort_values('ts',kind='stable')
v=pd.to_numeric(T.value,errors='coerce').where(lambda x:x.notna(),T.result.map({'yes':1.,'no':0.})); T['pay']=np.where(T.buy,1-v,v)*100; T=T[T.pay.notna()]
def run(T,q98,q99,cap,pull):
    x=T.assign(a=q99*T.s99+q98*T.s98); x=x[x.a>0]; g=x.groupby(['ticker','buy'],sort=False); 
    if pull: x=x[x.ts<g.ts.transform('min')+pd.Timedelta('60s')]; g=x.groupby(['ticker','buy'],sort=False)
    o=g.agg(a=('a','sum'),t0=('ts','min'),pay=('pay','first'),event=('event','first'),close=('close','first')).reset_index(); o['k']=np.floor(np.minimum(o.a,cap)); o=o[(o.k>=1)&(o.t0>='2024-07-01')]
    fee=np.where(o.t0>='2025-04-01',np.ceil(o.k*1.75*.02*.98-1e-9)/100,0); o['usd']=o.k*(o.pay-2)/100-fee; return o
R=[]
for lab,q98,q99,pull in(('team: half, first minute',0,.5,True),('all of 99+, first minute',0,1,True),('half of 99+, stays to close',0,.5,False),('all of 99+, stays to close',0,1,False),('99+ all, 98 half, stays',.5,1,False),('99+ all, 98 all, stays',1,1,False),('99+ all, 98 half, first minute',.5,1,True),('99+ all, 98 all, first minute',1,1,True)):
    for cap in(20,100,1000):
        o=run(T,q98,q99,cap,pull); r=dict(rule=lab,cap=cap)
        for h,a,b in(('H2_2024','2024-07-01','2025-01-01'),('H1_2025','2025-01-01','2025-07-01')):
            z=o[(o.t0>=a)&(o.t0<b)]; day=z.close.dt.floor('D'); d=z.usd.groupby(day.dt.tz_localize(None)).sum().reindex(pd.date_range(a,pd.Timestamp(b)-pd.Timedelta('1D')),fill_value=0.); w=d.resample('W').sum(); rng=np.random.default_rng(1); B=[rng.choice(w.values,len(w)).sum() for _ in range(3000)]; e=d.cumsum()
            r|={h+'_fills':len(z),h+'_eq':(z.pay-2).mean(),h+'_perct':100*z.usd.sum()/z.k.sum(),h+'_usd':d.sum(),h+'_lo':np.quantile(B,.05),h+'_hi':np.quantile(B,.95),h+'_fall':(e-np.maximum(e.cummax(),0)).min(),h+'_spent':(z.k*.02).sum()}
        R.append(r)
R=pd.DataFrame(R); os.makedirs('out',exist_ok=True); R.to_csv(os.path.dirname(os.path.abspath(__file__))+'/out/rest.csv',index=False,float_format='%.2f'); pd.set_option('display.width',260); print(R.round(2).to_string(index=False))
T.to_parquet(RUN+'T98.parquet')
