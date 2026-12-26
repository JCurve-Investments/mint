"""TM-LEARN: weights from the original engine (that part is run, not rebuilt); money, financing and twin by own code."""
import warnings; warnings.filterwarnings("ignore")
import sys,datetime as dt,time; sys.dont_write_bytecode=True
from own import *
os.chdir("/home/user/wt/ll06yn/research/gold"); sys.path[:0]=["/home/user/wt/ll06yn/research/timemachine","/home/user/wt/ll06yn/research/gold"]
import engine,sim,study_gold as SG
t0=time.time(); D1=sim.Data("btc"); E1=engine.simulate("btc",D=D1,start_date=dt.date(2017,1,1)); D2=SG.GoldLH(); E2=engine.simulate("gold",D=D2,start_date=dt.date(2005,1,3)); os.chdir("/tmp/work/reva"); print("engine",round(time.time()-t0),"s")
W={}
for a,E,D_,s in (("btc",E1,D1,"2017-01-01"),("gold",E2,D2,"2005-01-03")):
    for k in("w_l","w_f"): x=pd.Series(E[k],pd.DatetimeIndex(pd.to_datetime(D_.days))-D); W[a,k]=x[s:]["2000":"2025-06-30"]
pd.to_pickle(W,"/tmp/work/reva/tmw.pkl")
W=pd.read_pickle("/tmp/work/reva/tmw.pkl"); P=px(); T=tb(); M=mint().best
G=pd.read_csv(f"{RAW}/b1/GCF.csv",index_col=0,parse_dates=True).close; G=G[(G>0)&(G.index<END)&(G.index.dayofweek<5)]; gr=G[~G.index.duplicated()].sort_index().pct_change().clip(-.25,.25)
f=pd.read_parquet(f"{RAW}/income/funding.parquet"); f=f[f.s=="BTCUSDT"]; FU=f.groupby(pd.to_datetime(f.t,unit="s").dt.normalize()).f.sum()
def band(x):
    c=0.; o=[]
    for v in x.fillna(0):
        if abs(v-c)>=.1 or (v==0 and c!=0): c=v
        o.append(c)
    return pd.Series(o,x.index)
def money(k,fin=None,late=0,cm=1.,const=False,btc=True,shift=0):
    L=[]
    for a,r,lag,c in (("btc",P.btc,1,.001),("gold",gr,2,.0005)):
        w=band(W[a,k]); w=w.reindex(pd.date_range(w.index[0],END-D)).ffill(limit=6).fillna(0)
        if const: w=w*0+w.mean()
        h=w.shift(lag+late).fillna(0); r=r.reindex(h.index).fillna(0); x=h*r-h.diff().abs().fillna(0)*c*cm
        if a=="btc" and fin is not None: x=x-h*(fin.reindex(h.index).fillna(.08/365) if isinstance(fin,pd.Series) else fin/365)
        L.append((x*(.1/365**.5/x.rolling(365,min_periods=90).std().shift(2)).clip(upper=5)).fillna(0))
    return pd.concat(L,axis=1).mean(axis=1).fillna(0)["2005-04-04":]
for lab,kw in (("plain",{}),("doubled cost",dict(cm=2.)),("late",dict(late=1)),("Bitcoin side pays 3% a year like MINT",dict(fin=.03)),("Bitcoin side pays the real funding (8% before 2020)",dict(fin=FU)),("constant holding of the same average",dict(const=True)),):
    m,n,w=stream(money("w_l",**kw)); show("TM-LEARN "+lab,m,n)
m,n,_=stream(money("w_l")); m1,n1,_=stream(money("w_f")); show("   learner over frozen",n1,n); print("average holdings",{k:round(float(band(v).mean()),2) for k,v in W.items()})
