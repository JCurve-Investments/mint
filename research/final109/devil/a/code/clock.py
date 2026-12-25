"""Own clock check: first matching headline after exactly known times, by file; and the minute at which Bitcoin's move before a price headline stops."""
import json,glob,re,numpy as np,pandas as pd
from zoneinfo import ZoneInfo
N="/mnt/project-files/news_test/";A=pd.read_parquet(N+"news_cd.parquet").assign(f="a");C=pd.read_parquet(N+"news_cd_part2.parquet").assign(f="c");R=[]
for g in glob.glob("/tmp/e8/raw/news/cd/*.json"):R+=json.load(open(g))
X=pd.DataFrame(R,columns=["t","title","source"]).assign(f="x");h=pd.concat([d[["t","title","f"]].assign(t=pd.to_datetime(d.t,utc=True,format="mixed").dt.tz_localize(None).astype("datetime64[s]")) for d in(A,C,X)]).dropna();h=h[h.t<"2025-07-01"].sort_values("t");print(h.groupby("f").t.agg(["size","min","max"]))
ny=lambda d,H,M:pd.Timestamp(d).tz_localize("America/New_York").replace(hour=H,minute=M).tz_convert("UTC").tz_localize(None)
F="2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15 2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14 2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13 2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18".split()
I="2021-10-13 2021-11-10 2021-12-10 2022-01-12 2022-02-10 2022-03-10 2022-04-12 2022-05-11 2022-06-10 2022-07-13 2022-08-10 2022-09-13 2022-10-13 2022-11-10 2022-12-13 2023-01-12 2023-02-14 2023-03-14 2023-04-12 2023-05-10 2023-06-13 2023-07-12 2023-08-10 2023-09-13 2023-10-12 2023-11-14 2023-12-12 2024-01-11 2024-02-13 2024-03-12 2024-04-10 2024-05-15 2024-06-12 2024-07-11 2024-08-14 2024-09-11 2024-10-10 2024-11-13 2024-12-11 2025-01-15".split()
def burst(T,rx,nm):
    q=h[h.title.str.contains(rx)].drop_duplicates("title");o=[]
    for t in T:
        d=(q.t-t).dt.total_seconds()/60;d=d[(d>-240)&(d<600)];b=np.arange(-240,600,15);n=np.histogram(d,b)[0]
        if n.sum()>=4:o.append((t,int(b[np.argmax(np.convolve(n,[1,1],"valid"))]),int(n.sum())))
    o=pd.DataFrame(o,columns=["t","lag","n"]);su=(o.t.dt.year<=2022)&(o.t>=pd.to_datetime(o.t.dt.year.astype(str)+"-03-22"))&(o.t<pd.to_datetime(o.t.dt.year.astype(str)+"-09-22"))
    print(nm,"minutes from release to densest half hour: ordinary",sorted(o.lag[~su]),"median",o.lag[~su].median(),"| summer to 2022",sorted(o.lag[su]),"median",o.lag[su].median());return o
burst([ny(d,14,0) for d in F],r"(?i)\bfed\b.*(?:rais|hike|cut|hold|keep|leave|pause|unchanged|bps|basis|rate)|fomc","Fed");burst([ny(d,8,30) for d in I],r"(?i)\bcpi\b|inflation","Inflation")
# minute price reaction, own words, own scoring: absolute move, no direction needed
m=pd.read_parquet("/tmp/e8/raw/t3/btc1m.parquet");lo=int(m.t.min());p=np.full(int(m.t.max())-lo+1,np.nan);p[m.t.values-lo]=m.c.values;p=np.log(pd.Series(p).ffill().values)
q=h[h.title.str.contains(r"(?i)\b(?:bitcoin|btc)\b")&h.title.str.contains(r"(?i)\b(?:breaks?|crosses|surpass\w*|tops|reclaims|falls below|drops below|dips below|slips below|crash\w*|plung\w*|soars?|surges?)\b")].drop_duplicates("title");i=(q.t.astype("int64")//60).values-lo;k=(i>3000)&(i+400<len(p));q,i=q[k],i[k]
s=np.where(q.title.str.contains(r"(?i)below|crash|plung"),-1,1)
def prof(j):b=np.arange(-330,60,30);r=[np.mean(s[j]*(p[i[j]+a+30]-p[i[j]+a]))*1e4 for a in b];return dict(zip(b.tolist(),np.round(r,1)))
su=((q.t.dt.year<=2022)&(q.t.dt.month*100+q.t.dt.day>=322)&(q.t.dt.month*100+q.t.dt.day<922)).values
print("signed move, hundredths of a percent, in the half hour starting x minutes from the stamp");print("ordinary",(~su).sum(),prof(~su));print("summer to 2022",su.sum(),prof(su))
for f in "acx":
    j=(q.f==f).values&~su
    if j.sum()>50:print(f,j.sum(),prof(j))
for y in range(2020,2026):
    j=(q.t.dt.year==y).values&~su
    if j.sum()>50:print(y,j.sum(),prof(j))
