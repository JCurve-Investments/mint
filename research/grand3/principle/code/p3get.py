import pandas as pd,subprocess,os,datetime as dt
D="/home/user/w/data/r3/principle/f1m/"; os.makedirs(D,exist_ok=True)
d=pd.read_parquet('/home/user/w/data/p226c2/income/funding.parquet'); d['T']=pd.to_datetime(d.t,unit='s').dt.round('min')
e=d[(d.f.abs()>=.005)&(d['T']<'2025-06-30 18:00')]; e=e.assign(r=e.f.abs()).sort_values(['T','r'],ascending=[True,False]).groupby('T').head(10)
e[["s","T","f"]].to_csv(D+"../p3_events.csv",index=False)
w=set()
for s,T in zip(e.s,e['T']):
    for x in (T-pd.Timedelta(hours=1),T+pd.Timedelta(hours=5)): w.add((s,x.strftime("%Y-%m-%d")))
L=[f"{s}-1m-{x}" for s,x in sorted(w) if x<="2025-06-30"]; print(len(e),len(L))
open(D+"../p3_urls.txt","w").write("\n".join(f"https://data.binance.vision/data/futures/um/daily/klines/{n.split('-1m-')[0]}/1m/{n}.zip" for n in L))
