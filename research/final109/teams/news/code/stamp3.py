"""How late are the stamps? (1) Bitcoin minutes before price headlines; (2) headlines around exactly timed public releases."""
import re,json,numpy as np,pandas as pd;from heads import heads;from stamp2 import U,Dn
h=heads();m=pd.read_parquet("/tmp/e8/raw/t3/btc1m.parquet");lo=int(m.t.min());p=np.full(int(m.t.max())-lo+1,np.nan);p[m.t.values-lo]=m.c.values;p=np.log(pd.Series(p).ffill().values)
q=h[h.title.str.contains(r"(?i)\bbitcoin\b|\bbtc\b")].copy();q["s"]=q.title.str.contains(U).astype(int)-q.title.str.contains(Dn).astype(int);q=q[q.s!=0];q["sd"]=(q.s-q.s.mean())/q.s.std()
i=(q.t.astype("datetime64[s]").astype("int64")//60).values-lo;vol=np.array([np.std(np.diff(p[k-10080:k:15])) if k>10080 else np.nan for k in i]);q["i"]=i;q["v"]=vol;q=q[np.isfinite(vol)&(i+300<len(p))]
def prof(g): return {b:round(float((g.sd*((p[g.i.values+b+15]-p[g.i.values+b])/g.v)).mean()),3) for b in range(-330,-150,15)}
iran_summer=lambda t:(t>=pd.Timestamp(t.year,3,22))&(t<pd.Timestamp(t.year,9,22))&(t.year<=2022)
su=np.array([iran_summer(t) for t in q.t])
print("minutes before stamp: start of each quarter hour");print("ordinary time",len(q[~su]),prof(q[~su]));print("Iran summer time (to 2022)",su.sum(),prof(q[su]))
import sys;sys.path[:0]=["/tmp/work/news"]
from rd import dates
from zoneinfo import ZoneInfo
R=[pd.Timestamp(d.year,d.month,d.day,8,30,tz=ZoneInfo("America/New_York")).tz_convert("UTC").tz_localize(None) for d in dates(10) if pd.Timestamp("2021-06-01")<=d<pd.Timestamp("2025-02-01")]
c=h[h.title.str.contains(r"(?i)\bcpi\b|inflation (?:data|report|falls|drops|rises|hits|cools|slows|comes|surges|jumps|eases)")]
L=[];
for t in R: L+=[(a-t).total_seconds()/3600 for a in c.t[(c.t>t-pd.Timedelta(hours=12))&(c.t<t+pd.Timedelta(hours=12))]]
print("inflation headlines by hour after the release",pd.Series(np.floor(np.array(L)*2)/2).value_counts().sort_index().loc[-6:9].to_dict())
fo=pd.read_csv("/home/user/wt/ll06yn/research/timemachine/data/store/e_fomc_release.csv.gz").t.str[:10];F=[pd.Timestamp(int(d[:4]),int(d[5:7]),int(d[8:]),14,0,tz=ZoneInfo("America/New_York")).tz_convert("UTC").tz_localize(None) for d in fo if "2021-06"<d<"2025-02"]
c=h[h.title.str.contains(r"(?i)\bfed\b.*(?:raises?|hikes?|cuts?|holds?|keeps?|leaves?|pause|unchanged|bps|basis)")];L=[]
for t in F: L+=[(a-t).total_seconds()/3600 for a in c.t[(c.t>t-pd.Timedelta(hours=12))&(c.t<t+pd.Timedelta(hours=12))]]
print("Fed decision headlines by hour",pd.Series(np.floor(np.array(L)*2)/2).value_counts().sort_index().loc[-6:9].to_dict())
