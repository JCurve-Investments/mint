"""Decomposition, T5, T6"""
from t1 import *
f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',parse_dates=['time'],index_col='time').last_funding_rate; f=f[:'2025-06-30']
fd=f.groupby(f.index.floor('D')).sum(); f30=(fd.rolling(30).mean()*365)
q=pd.DataFrame(dict(perp=f30.reindex(ix),cme=(p.b*365/p.dte.where(p.dte>=5)).rolling(21,min_periods=10).mean(),rf=p.rf,up=p.S/p.S.shift(63)-1)).dropna(); q['A']=100*(q.perp-q.cme); q['B']=100*(q.cme-q.rf); q['all']=q.A+q.B
def ols(y,X,l=63):
    X=np.c_[np.ones(len(X)),X]; b=np.linalg.lstsq(X,y,rcond=None)[0]; u=(y-X@b)[:,None]*X; S=u.T@u
    for k in range(1,l+1): g=u[k:].T@u[:-k]; S+=(1-k/(l+1))*(g+g.T)
    V=np.linalg.inv(X.T@X); return b,np.sqrt(np.diag(V@S@V))
print('points a year above bills: perp / of which perp less CME / CME less bills'); print(q.groupby(q.index.year)[['all','A','B']].mean().round(1)); print('2020 on',q[['all','A','B']].mean().round(2).to_dict(),'2022 on',q['2022':][['all','A','B']].mean().round(2).to_dict())
for a in('2020','2022'):
    z=q[a:]
    for c in('B','A','all'): b,s=ols(z[c].values,z.up.values*100/10); print(a,c,'level when Bitcoin is flat %.2f (%.2f), per +10%% in a quarter %.2f (%.2f)'%(b[0],s[0],b[1],s[1]))
    u=z.up.clip(lower=0)*10; b,_=ols(z.B.values,z.up.values*10); print('   average CME part %.2f = flat level %.2f + rises %.2f'%(z.B.mean(),b[0],b[1]*(z.up*10).mean()))
print('FTX month: perp less CME, Nov 2022',q.loc['2022-10-15':'2023-01-15','A'].resample('ME').mean().round(1).to_dict())
# T5
base=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).held.reindex(ix).ffill().shift(1).fillna(0)
cf=p.yb.shift(1)+.001; cs=p.rf.shift(1)+.0025; pf=f30.reindex(ix).shift(1)
def t5(alt,cost_alt,ret_alt,nm,tie=0.):
    st=0; out=np.zeros(len(ix)); h=np.zeros(len(ix)); rcoin=mC.values-0; 
    for t in range(1,len(ix)):
        d=cost_alt.iloc[t]-cs.iloc[t] if np.isfinite(cost_alt.iloc[t]) else 9
        out[t]=st*base.iloc[t]*(ret_alt.iloc[t]-rcoin[t]) if t else 0
        n=1 if d<-.02 else (0 if d>0 else st); 
        if n!=st: out[t]-=.5*0+2*5e-4*base.iloc[t]
        st=n; h[t]=st*(base.iloc[t]>0)
    a=.5*pd.Series(out,ix); print('T5',nm,'account, MINT full: all',stat(a),'2022',stat(a,'2022'),'2023',stat(a,'2023'),'days used 2022 on %.3f'%h[ix>='2022'].mean(),years(a)); return a
a=t5('fut',cf,p.fr+p.tb-.001*p.days/365,'future + bills'); a.to_csv('daily_t5.csv')
fs=fd.cumsum(); fa=(fs.reindex(ix)-fs.reindex(ix).shift(1)).fillna(0)
t5('perp',pf,p.S.pct_change().fillna(0)+p.tb-fa,'perpetual + bills (own margin on exchange)')
