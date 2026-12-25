"""T3 rebuilt simply: vectorised state, daily pair return, margin rule as written in PLAN.md; also T1 sign and cost by hand on a few coins."""
import sys;sys.dont_write_bytecode=True
import numpy as np,pandas as pd,json
R='/home/user/w/run/r3/reopened/';d=pd.read_pickle(R+'panel.pkl');mem=pd.read_pickle(R+'mem.pkl');P=d['P'];ix=P['c'].index
t=pd.to_numeric(pd.read_csv('/home/user/w/data/p226/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna();tb=(t/36500).reindex(pd.date_range('2017-01-01',ix[-1])).ffill().reindex(ix)
I='/home/user/w/data/raw/income/';f=pd.read_parquet('/home/user/w/data/p226c2/mind/funding.parquet');co=set(d['S'].columns);pp=set(pd.read_parquet(I+'perp.parquet',columns=['s']).s);lead=[s for s in f.groupby('s').t.min().sort_index().sort_values(kind='stable').index if s in co and s in pp][:30]
bad={'USDCUSDT','BTCDOMUSDT','DEFIUSDT','BLUEBIRDUSDT','FOOTBALLUSDT','BTCSTUSDT'}
new=[c for c in P['c'] if c in d['map'] and c not in lead and c not in bad and mem[c].any()];print('coins',len(new))
c=P['c'][new];s=pd.DataFrame({k:d['S'][d['map'][k]].reindex(ix) for k in new});v=pd.DataFrame({k:d['SV'][d['map'][k]].reindex(ix) for k in new});F=d['F'][new]
flat=(P['h'][new]==c)&(P['o'][new]==c)&(c.diff()==0);c=c.mask(flat)
rs=s.pct_change(fill_method=None);rp=c.pct_change(fill_method=None);up=(P['h'][new]/c.shift(1)-1).fillna(rp)
ok=rs.notna()&rp.notna();el=mem[new]&c.notna()&s.notna()&(v.rolling(30,min_periods=20).median().shift(1)>=1e6)
h=d['cost'].pivot(index='m',columns='sym',values='half_bp').reindex(columns=new);h.index=pd.to_datetime(h.index);h=h.reindex(ix,method='ffill');h=h.T.fillna(h.median(axis=1)).T.fillna(1.)/1e4;leg=.0015+2.5*h
r7=F.rolling(7,min_periods=7).mean()*365;T=tb*365
def out(kc=1.,late=1,marg=True,ent=.05/.75,cost=True,frozen=False,rs=rs,rp=rp):
    # state known at the close of day j, traded at close j+1, earns from j+2
    hi=r7.gt(np.maximum(.10,T) if frozen else T+ent,axis=0);lo=~r7.gt(T,axis=0);st=pd.DataFrame(np.nan,ix,new).mask(hi,1.).mask(lo,0.).where(r7.notna(),0.).ffill().fillna(0)
    # simplification: a coin leaves the list = closed; the state itself runs on
    pos=(st.shift(1+late).fillna(0)>0)&el.shift(1).fillna(False).astype(bool)&ok;p=pos.astype(float);chg=(p-p.shift(1).fillna(0)).abs()
    pair=.75*(rs-rp+F.fillna(0)).fillna(0)*p;pen=0.;hit=pos&(up>=.25/.75-.025) if marg else pos&False
    if marg: # fresh .25 margin every day (generous): squeezed out at +30.8%
        pair=pair.mask(hit,.75*(rs-(.25/.75-.025)+F.fillna(0))-.75*(.005)-2*.75*leg*kc)
    y=pair-p.mul(tb,axis=0)-(chg*.75*leg*kc if cost else 0);n=el.sum(axis=1).clip(lower=10);return y.sum(axis=1)/n,hit,p,n
def msd(x,L=91):
    x=np.asarray(x);g=np.random.default_rng(3);n=len(x);k=n//L;Q=np.r_[0,np.cumsum(np.r_[x,x])];a=g.integers(0,n,(4000,k));m=(Q[a+L]-Q[a]).sum(1)/(k*L);return round(36500*x.mean(),2),round(36500*m.std()*(k*L/n)**.5,2)
O={}
for nm,kw in dict(plain={},no_margin_rule=dict(marg=False),no_cost=dict(cost=False),both_free=dict(marg=False,cost=False),double=dict(kc=2.),no_delay=dict(late=0)).items():
    y,hit,p,n=out(**kw);O[nm]=msd(y['2022':]);print(nm,O[nm],'hits',int(hit['2022':].values.sum()),'in',round(float((p.sum(axis=1)/n)['2022':].mean()),2),{str(a):round(100*q.sum(),1) for a,q in y['2021':].groupby(y['2021':].index.year)})
a=out()[0]-out(frozen=True)[0];O['T4 plain less frozen']=msd(a['2022':]);print('T4',O['T4 plain less frozen'])
json.dump(O,open('/home/user/w/r/research/grand3/review/kraken/out/t3simple.json','w'),indent=1)
