import sys,os,json,warnings,numpy as np,pandas as pd; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/mint/research/refine/bench"); os.environ.setdefault("E8_RAW","/tmp/e8/raw")
from dd import *
D="/tmp/e8/raw/refine_intel/"; OUT="/home/user/mint/research/refine/intel/out/"
OLD="BTC ETH BNB XRP ADA LTC LINK DOGE SOL".split(); NEW="BCH TRX ETC XLM EOS ATOM NEO ALGO DOT AVAX UNI AAVE FIL XMR DASH ZEC".split()
def save(n,o): json.dump(clean(o),open(OUT+n+".json","w"),indent=1)
def panel_h():
    """hour stamps = END of the bar. returns idx, coins, dict of (T,N) arrays o h l c"""
    d=pd.read_parquet(D+"h1.parquet"); d["t"]=pd.to_datetime(d.t.astype("int64"),unit="ms")+pd.Timedelta("1h"); d=d[d.t<=END]; idx=pd.date_range("2019-10-01",END,freq="h"); S=[s for s in OLD+NEW if s in set(d.s)]
    A={k:d.pivot_table(index="t",columns="s",values=k).reindex(idx)[S].values for k in "ohlcq"}
    if os.path.exists(D+"mark.parquet"):  # highs of the mark price (what closes a position); last-trade high only where no mark bar exists
        m=pd.read_parquet(D+"mark.parquet"); m["t"]=pd.to_datetime(m.t.astype("int64"),unit="ms")+pd.Timedelta("1h"); m=m[(m.t<=END)&(m.mh>0)]; q=m.pivot_table(index="t",columns="s",values="mh").reindex(idx).reindex(columns=S).values; A["mh"]=np.where(np.isfinite(q),q,A["h"]); A["has_mark"]=np.isfinite(q)
        b=pd.read_parquet(f"{RAW}/trend/btc_ohlc.parquet").reindex(idx); g=~A["has_mark"][:,0]; A["mh"][g,0]=(A["c"][:,0]*np.maximum(b.h/b.c,1).values)[g]   # Bitcoin hours without a mark bar: the coin's own high
    else: A["mh"]=A["h"]
    return idx,S,A
def roll(x,n,mn=None): return pd.DataFrame(x).rolling(n,min_periods=mn or int(.9*n)).mean().values
def fwd_max(h,c,n):
    """greatest high of the next n bars over the close now, -1"""
    m=pd.DataFrame(h[::-1]).rolling(n,min_periods=int(.9*n)).max().values[::-1]; o=np.full_like(c,np.nan); o[:-1]=m[1:]; o[-n:]=np.nan; return np.maximum(o/c-1,0)
def relmin():
    """official release minutes (epoch minutes): CPI, jobs, Fed"""
    import re
    rd=lambda r:[x for x in open(f"{RAW}/refine_cost/rel{r}.txt").read().split() if re.fullmatch(r"\d{4}-\d\d-\d\d",x) and "2019-10-01"<=x<"2025-07-01"]
    fo=sorted({x[8:16] for f in ("fomc","fomc20") for x in re.findall(r"monetary20\d{6}a",open(f"{RAW}/refine_cost/{f}.html").read())}); un={"20200303","20200315","20200323","20200331","20200827"}; fo=[x for x in fo if "20200101"<=x<"20250701" and x not in un]
    u=lambda d,t:np.array((((pd.DatetimeIndex(d)+pd.Timedelta(t)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None))-pd.Timestamp("1970-01-01"))//pd.Timedelta("1min"))
    return dict(cpi=u(rd(10),"8h30min"),jobs=u(rd(50),"8h30min"),fed=u(fo,"14h"))
def ols(X,y,lam=1e-3):
    m,s=X.mean(0),X.std(0)+1e-12; Z=np.c_[np.ones(len(X)),(X-m)/s]; b=np.linalg.solve(Z.T@Z+lam*len(X)*np.diag(np.r_[0,np.ones(X.shape[1])]),Z.T@y); return lambda Q:np.c_[np.ones(len(Q)),(Q-m)/s]@b
def bidx(n,L=91,B=1000,seed=5):
    r=np.random.default_rng(seed); return np.concatenate([(r.integers(0,n,(B,int(np.ceil(n/L))))[...,None]+np.arange(L))%n],-1).reshape(B,-1)[:,:n]
def heads():
    """headlines with the corrected clock; titles stay in memory only"""
    P="/mnt/project-files/news_test/"; a=pd.read_parquet(P+"news_cd.parquet",columns=["t","title","source"]); b=pd.read_parquet(P+"news_cd_part2.parquet",columns=["t","title","source"]); a["t"]=pd.to_datetime(a.t,utc=True).dt.tz_localize(None).astype("datetime64[us]"); b["t"]=pd.to_datetime(b.t,utc=True).dt.tz_localize(None).astype("datetime64[us]")
    import glob
    c=pd.DataFrame([z[:3] for f in glob.glob("/tmp/e8/raw/news/cd/*.json") for z in json.load(open(f))],columns=["t","title","source"]); c["t"]=pd.to_datetime(c.t,utc=True).dt.tz_localize(None).astype("datetime64[us]")
    x=pd.concat([a,b,c]); x=x[x.source!="blockworks"].drop_duplicates(["t","title","source"]).reset_index(drop=True); s=np.zeros(len(x),bool)
    for u,v in (("2020-03-21","2020-09-21"),("2021-03-22","2021-09-22"),("2022-03-22","2022-09-22")): s|=x.t.between(u,v).values
    x["t"]=x.t-pd.to_timedelta(np.where(s,4.5,3.5),unit="h"); x=x.sort_values("t",kind="stable").drop_duplicates(["title","source"]).reset_index(drop=True); assert x.t.max()<END; return x
ALARM=r"(?i)hack|exploit|insolven|solvency|bank run|withdraw|liquidity cri|liquidity crunch|bankrupt|halt|suspend|freez|frozen|pause|depeg|de-peg|contagion|war\b|invasion|invade|missile|attack|sanction|emergency|collapse|default|lawsuit|sues|charged|ban\b|bans\b|tariff"
