import sys; part=sys.argv[1]; sys.path[:0]=['/home/user/mint/research/bottle2/gold','/home/user/mint/research/bottle2']
from load import *; import base; from base import *
R=np.random.default_rng(7); y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); y['date']=pd.to_datetime(y.date).astype('datetime64[ns]'); y=y[y.date<END]
G=px('GLD').close; ix=G.index; Q=lambda m,c='c':y[y.m==m].set_index('date')[c].pipe(lambda s:s[~s.index.duplicated()]).reindex(ix,method='ffill')
W=real.gld(); d=pd.DatetimeIndex(W['days']); tb=pd.Series(W['ir']/252,d).reindex(ix).ffill().shift(1).fillna(0)
fund=lambda s:px(s).adj.reindex(ix).ffill().pct_change()-tb
O=dict(silver=fund('SLV'),copper=Q('HG=F').pct_change(),oil=fund('USO'),miners=fund('GDX'),bonds=Q('ZB=F').pct_change(),shares=fund('SPY')); O.update({k:Q(v).pct_change() for k,v in dict(AUD='6A=F',GBP='6B=F',CAD='6C=F',EUR='6E=F',JPY='6J=F',MXN='6M=F',NZD='6N=F',CHF='6S=F').items()})
O={k:v.clip(-.25,.25) for k,v in O.items()}; g=G.pct_change()-tb; vol=lambda r:(r.pow(2).ewm(halflife=20,min_periods=40).mean()**.5*252**.5)
def pair(k,form='B',sig='50/200',lag=0,cost=.0003,only=None):
    o=O[k]; vg,vo=vol(g),vol(o); b=pd.Series(1.,ix) if form=='A' else (vg/vo).clip(.1,4)
    sp=g-b.shift(1)*o; L=np.log1p(sp.clip(-.5,.5).fillna(0)).cumsum(); L[sp.isna()]=np.nan
    if sig=='mom': s=np.sign(L-L.shift(120))
    else: a,c=map(int,sig.split('/')); s=np.sign(L.rolling(a).mean()-L.rolling(c).mean())
    v=vol(sp); lev=(.10/v).clip(upper=1); lev=np.minimum(lev,1/b)
    lev=lev.copy(); # rebalance size weekly
    lev[~(pd.Series(np.arange(len(ix))%5==0,ix)|(s!=s.shift()))]=np.nan; lev=lev.ffill(); bb=b.copy(); bb[lev.index[~(pd.Series(np.arange(len(ix))%5==0,ix)|(s!=s.shift()))]]=np.nan; bb=bb.ffill()
    w=(s*lev); 
    if only: w=w.clip(lower=0) if only>0 else w.clip(upper=0)
    w=w.shift(lag).fillna(0); wg=w; wo=-w*bb.shift(lag); c=((wg-wg.shift(1)).abs()+(wo-wo.shift(1)).abs())*cost
    r=wg.shift(1)*g+wo.shift(1)*o-c; return r.where(sp.shift(1).notna())
def book(**k): return pd.concat({m:pair(m,**k) for m in O},axis=1)
lo,hi=dict(dev=('2006-01-01','2015-12-31'),exam=('2016-01-01','2025-06-30'),late=('2024-01-01','2025-06-30'))[part]
sr=lambda r:r.mean()/r.std()*252**.5
def se(r): m=r.groupby(r.index.to_period('Q')).agg(['sum','count']); m=m['sum']; return m.std()*len(m)**.5/len(r)*252/(r.std()*252**.5)
X=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); X.index=X.index.astype('datetime64[ns]'); e=(X.e1-X.tb)
al=lambda r:r.shift(-1).rename('s') # X row t = return t->t+1
def show(nm,r):
    q=r[lo:hi].dropna(); j=X.join(al(r),how='inner').loc[lo:hi].dropna(subset=['s']); f=.08/(j.s.std()*252**.5); print('%-26s Sharpe %+.2f (%.2f) link E1 %+.2f | at 8%% swing: '%(nm,sr(q),se(q),j.s.corr(j.e1)),{k:'%+.1f (%.1f)'%(25200*f*j.s[j[k]].mean(),25200*f*j.s[j[k]].std()/j[k].sum()**.5) for k in('sideways','false','rally_decline')})
if __name__=='__main__':
    ej=e[lo:hi]; print(part,'E1 Sharpe %.2f (%.2f)'%(sr(ej),se(ej)),{k:'%+.1f'%(25200*.08/(ej.std()*252**.5)*ej[X.loc[lo:hi,k]].mean()) for k in('sideways','false','rally_decline')},'per 8% swing')
    B=book(); print('pairs alone:',{k:round(sr(B[k][lo:hi].dropna()),2) for k in B}); M=B.mean(axis=1); show('MAIN form B',M)
    show('no cost',book(cost=0).mean(axis=1)); show('double cost',book(cost=.0006).mean(axis=1)); show('a day later',book(lag=1).mean(axis=1)); show('form A equal dollars',book(form='A').mean(axis=1))
    for s in('20/100','100/300','mom'): show(s,book(sig=s).mean(axis=1))
    show('gold side long only',book(only=1).mean(axis=1)); show('gold side short only',book(only=-1).mean(axis=1))
    cur=['AUD','GBP','CAD','EUR','JPY','MXN','NZD','CHF']; show('8 currencies',B[cur].mean(axis=1)); show('6 others',B.drop(columns=cur).mean(axis=1))
    show('gold trend both ways alone',np.sign(G.rolling(50).mean()-G.rolling(200).mean()).shift(1)*g*(.1/vol(g)).shift(1).clip(upper=1))
    # why: does it differ from gold trend and from the other legs' own trends
    j=X.join(al(M),how='inner').loc[lo:hi].dropna(subset=['s']); E_=(j.e1-j.tb); n=lambda x:x/x.std()
    for wt in(.25,.5): z=n(E_)*(1-wt)+n(j.s)*wt; print('  E1 with %.0f%% of risk in pairs: Sharpe %.2f, gain at 8%% swing %+.2f; weak conditions'%(100*wt,sr(z),8*(sr(z)-sr(E_))),{k:'%+.1f'%(25200*.08/(z.std()*252**.5)*z[j[k]].mean()) for k in('sideways','false','rally_decline')})
    # planted
    P=M[lo:hi].dropna(); t=P-P.mean()+.4*P.std()/252**.5; print('  planted .4: seen as %.2f (%.2f) -> %s'%(sr(t),se(t),'found' if sr(t)>2*se(t) else 'NOT found above two errors'))
