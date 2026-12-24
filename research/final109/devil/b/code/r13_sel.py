"""Dated futures only when they look dearer than the last 30 days of funding: Chicago one-month (team's joined table, raw premiums) and Binance quarterlies (own table)."""
from common_b import *
T=pd.read_parquet("/tmp/work/f109_deriv/out/t1.parquet"); F=pd.read_parquet(f"{RAW}/income/funding.parquet"); F["d"]=pd.to_datetime(F.t,unit="s").dt.normalize()
o=[]
for c in ("BTC","ETH"):
    f=F[F.s==c+"USDT"].groupby("d").f.sum(); t=T[T.c==c].copy()
    for _,r in t.iterrows():
        p=pd.Period(r.m,"M"); lf=max(d for d in pd.date_range(p.start_time,p.end_time.normalize()) if d.weekday()==4); past=100*f[lf-pd.Timedelta(days=30):lf].mean()*r.days; o.append((c,r.m,r.net,r.prem>past+.06,r.prem>1.5*past+.06))
Q=pd.DataFrame(o,columns="c m net take take2".split())
for nm,k in (("all",Q.net<99),("since 2022",Q.m>="2022-01")):
    for a in ("take","take2"):
        q=Q[k]; x=(q.net*q[a]).groupby(q.m).mean(); y=q.net.groupby(q.m).mean(); print(nm,a,f"always {y.mean():+.3f} ({y.std()/len(y)**.5:.3f}), only when dearer {x.mean():+.3f} ({x.std()/len(x)**.5:.3f}) % a month, used {q[a].mean():.0%}, upper {x.mean()+1.645*x.std()/len(x)**.5:+.3f}")
