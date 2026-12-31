"""Is the ranking about COINS, or about the DAY inside the month?"""
from brk import *
mean_=(C1.where(size>1e7).ffill(limit=2)); 
def rho(d,a,y,B=600):
    x=d.dropna(subset=[a,y]); p=x[a].rank().values; q=x[y].rank().values; g=list(x.reset_index(drop=True).groupby(x.mo.values).indices.values()); c=lambda i:np.corrcoef(p[i],q[i])[0,1]; b=[c(np.concatenate([g[k] for k in rng.integers(0,len(g),len(g))])) for _ in range(B)]; return f'{c(np.arange(len(p))):+.3f} ({np.std(b):.3f}, n {len(p)})'
lc=np.log(C1.ffill()); liq=size>1e7
for n,k in(('highs',1),('lows',-1)):
    E=ev(k); E=E[E.t>='2021-12-12'].copy(); print('\n==',n)
    m={}
    for t in E.t.unique():
        s=liq.columns[liq.loc[t]&C1.loc[t].notna()]; y=(lc.loc[t+20*D,s]-lc.loc[t,s]); m[t]=(y.median(),np.log(np.exp(y).mean()),y.mean())
    M=pd.DataFrame(m,index=['med','avg','ew']).T
    for c in M: E['r_'+c]=E.raw-E.t.map(M[c]); E['m_'+c]=E.t.map(M[c])
    E['zr']=E.r_med/E.sd; E['za']=E.r_avg/E.sd; E['wk']=E.t.dt.to_period('W')
    beta=(lr.rolling(60,min_periods=40).cov(lr.where(liq).median(axis=1))).div(lr.where(liq).median(axis=1).rolling(60,min_periods=40).var(),axis=0); E['zb']=[(r-min(max(beta.at[t,s],0),3)*x)/v for r,t,s,x,v in zip(E.raw,E.t,E.s,E.m_med,E.sd)]
    for a in('score','p_taker','p_low'):
        print(a,'| inside month: raw',link(E,a),'less median coin',link(E,a,'zr'),'less average coin',link(E,a,'za'),'beta-adjusted',link(E,a,'zb')); print('    same DAY only, 3 or more:',link(E,a,'f',by='t',mn=3),' 5 or more:',link(E,a,'f',by='t',mn=5),'10 or more',link(E,a,'f',by='t',mn=10))
        d=E.dropna(subset=[a]).groupby('t').agg(a=(a,'mean'),m=('m_med','first'),mo=('mo','first'),n=('s','size')).reset_index(); d['b']=(np.log(C1.BTCUSDT).shift(-20)-np.log(C1.BTCUSDT)).reindex(d.t).values
        print('    day averages against the market next 20 days: inside month',link(d,'a','m'),'over the whole period',rho(d,'a','m'),'| Bitcoin inside month',link(d,'a','b'),'whole period',rho(d,'a','b'))
    # what inside-month ranking alone makes from a clue that only follows the past price: the market's own past 5-day move
    p5=lr.where(liq).median(axis=1).rolling(5).sum(); E['mp']=-E.t.map(p5); print('  placebo: minus the market past 5-day move, inside month',link(E,'mp'),'whole period',rho(E,'mp','f'))
    # money, coins against coins of the same week
    z=E.dropna(subset=['score']); z=z[z.groupby('wk').s.transform('size')>=6]; hi=z.score>z.groupby('wk').score.transform('median'); 
    for c in('r_med','simple'): d=(z[hi].groupby('mo')[c].mean()-z[~hi].groupby('mo')[c].mean()); print('  better less worse half of the same week,',c,'%.2f%% (%.2f)'%(100*d.mean(),100*d.std()/len(d)**.5))
