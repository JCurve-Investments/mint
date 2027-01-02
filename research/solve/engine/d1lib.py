import numpy as np,pandas as pd,zipfile
T='/tmp/solve_eng/'
TURN={'Value':3.5,'Quality':3.5,'Profitability':4,'Investment':4,'Low Leverage':3,'Size':3,'Debt Issuance':4,'Accruals':5,'Low Risk':5,'Momentum':10.2,'Profit Growth':12,'Seasonality':14,'Short-Term Reversal':36}
TAX=dict(gbr=.0025,fra=.0015,ita=.0005,esp=.001,hkg=.001,che=.00075)
LAB=pd.read_csv(T+'Cluster_Labels.csv').set_index('characteristic').cluster.str.strip()
def turn(j): return 8 if j=='mispricing_perf' else 7 if 'niq' in j or 'saleq' in j else 5 if j.startswith('qmj') else TURN[LAB[j]]
ME=lambda i: pd.DatetimeIndex(i).normalize()+pd.offsets.MonthEnd(0)
def mkt(cs):
    z=zipfile.ZipFile(T+'mkt.zip'); d=pd.read_csv(z.open(z.namelist()[0])); d=d[(d.date<'2025-07-01')&d.location.isin(cs)]; p=d.pivot_table(index='date',columns='location',values='ret'); p.index=ME(p.index); return p
def scaled(d,M,side,fixed,taxes=True):
    """per country: gross and yearly-cost-charged returns of each style, hedged and sized to 10% a year by its past 36 months."""
    G,K={},{}
    for c,g in d.groupby('location'):
        R=g.pivot_table(index='date',columns='name',values='ret'); R.index=ME(R.index); m=M[c].reindex(R.index)
        v=m.rolling(36,min_periods=24).var(); be=R.rolling(36,min_periods=24).cov(m).div(v,axis=0).shift(1); h=R-be.mul(m,axis=0)
        w=(.1/12**.5/h.rolling(36,min_periods=24).std().shift(1)).clip(upper=3); s=side+(TAX.get(c,0) if taxes else 0)
        cost=pd.Series({j:(turn(j)*s+fixed)/12 for j in R})
        G[c]=h*w; K[c]=w.mul(cost,axis=1)
    return G,K
def sr(x): x=pd.Series(x).dropna(); return x.mean()/x.std()*12**.5
def err(x,L=12,B=4000,seed=5):
    x=pd.Series(x).dropna().values; n=len(x); r=np.random.default_rng(seed); k=int(np.ceil(n/L)); s=r.integers(0,n,(B,k)); i=((s[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n]; y=x[i]; return float((y.mean(1)/y.std(1)*12**.5).std())
