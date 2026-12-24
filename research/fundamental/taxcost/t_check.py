from led import *
# 1. conservation, 2. agreement with audit ledger, 3. hand-worked trades
one=lambda r:f"{r['cagr']:.2f} sh {r['sharpe']:.2f} dd {r['dd']:.1f} vol {r['vol']:.2f} end {r['end']:.0f} gap {r['gap']:.1e} ord {r['orders_btc']:.0f}/{r['orders_gold']:.0f} turn {r['turn']:.1f} exp {r['maxexp']:.2f}"
import time;t=time.time();x=run();print("base",one(x),{k:round(v) for k,v in x['items'].items()},time.time()-t)
print("frictionless no pair no interest (audit 26.98)",one(run(pair=False,pf=0,ps=0,fs=0,gs=0,gy=0,inc=0)))
print("no pair, .09% (audit 24.9 with old charges, 3% funding)",one(run(pair=False)))
for c in list(CASES)[1:]: r=after(c); print(c,one(r),round(r['items']['tax']))
r=after("IN-VDA",pair=False);print("no pair VDA (audit 14.5 old charges)",one(r)); r=after("IN-SPEC",pair=False);print("no pair SPEC (18.1)",one(r))
for v in (dict(btc="coin",pair=False),dict(btc="etf",pair=False),dict(btc="dfut",pair=False,start="2020-08-01"),dict(btc="coin"),dict(gold="fut"),dict(gold="token"),dict(lotp=107,lotc=11,lotg=65,gmin=.35,cap0=1000.),dict(delay=1),dict(reset=.05)): print(v,one(run(**v)))
print("basis cost a year",{y:round(100*v,1) for y,v in BAS.groupby(BAS.index.year).sum().items()},{y:round(36500*v,1) for y,v in BAS.groupby(BAS.index.year).mean().items()})
# hand: buy and hold one coin book, tax 31.2% on the single gain
W=pd.DataFrame({0:np.ones(len(IDX))},IDX); z=np.zeros(len(IDX)); K=dict(W=W,G_=z,btc="coin",pair=False,cf=0,cs=0,gs=0,gy=0,inc=0,reset=None)
r=after("IN-VDA",**K); p=PX; a,b=p[r['r'].index[0]-pd.Timedelta(days=1)],p["2025-06-27 00:00"]; print("hand hold",r['end'],10000+5000*(b/a-1)*(1-.312),"net30",after("NET30",**K)['end'],10000+5000*(b/a-1)*.7)
# hand: +50% trade then a losing trade: strict case taxes the winner fully
