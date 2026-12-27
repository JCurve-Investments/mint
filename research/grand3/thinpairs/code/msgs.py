"""How many price changes a second do 20 moving orders need? Sample of minutes on design months: the 20 pairs of that hour, busy pair second by second."""
import json; from dyn import *; import ticks
from concurrent.futures import ThreadPoolExecutor
rg=np.random.default_rng(4); O={}; rows=[]
for m in ("2024-03","2024-08","2025-02"):
    nm,X,live,br=feats(m); S=np.where(live,X["r60"]*X["dev1d"],-np.inf); r,_=ranks(S,live); t0=pd.Timestamp(m+"-01")
    chg=[(np.sum((r[:,j]<20)&(r[:,j-1]>=20))) for j in range(1500,S.shape[1],7)]; O["pairs changed a minute "+m]=round(float(np.mean(chg)),2)
    days=[int(x) for x in rg.choice(np.arange(1,S.shape[1]//1440),4,replace=False)]+([4] if m=="2024-08" else [2] if m=="2025-02" else [])
    for d in days:
        ds=(t0+pd.Timedelta(days=d)).strftime("%Y-%m-%d"); H=r[:,d*1440:(d+1)*1440]<20; co=[i for i in np.flatnonzero(H.any(1))]; b=[nm[i] for i in co]; b=[x[:-5] if x.endswith("FDUSD") else x[:-4] for x in b]
        ub=sorted(set(b)); 
        with ThreadPoolExecutor(6) as ex: U=dict(zip(ub,ex.map(lambda x:ticks.sec(x+"USDT",ds),ub)))
        for th in (.001,.003,.005):
            tot=np.zeros(86400)
            for i,x in zip(co,b):
                if U[x] is None: continue
                c=np.log(U[x][0]); on=np.repeat(H[i],60); last=c[0]; ev=np.zeros(86400)
                for s in range(1,86400):
                    if on[s] and abs(c[s]-last)>=th: ev[s]=1; last=c[s]
                tot+=ev
            rows.append((ds,th,tot.mean(),np.convolve(tot,np.ones(10),"same").max(),tot.sum()))
D_=pd.DataFrame(rows,columns="day tol per_s max10s day_total".split()); O["orders by tolerance"]={str(k):dict(per_second=round(g.per_s.mean(),2),worst_10s=int(g.max10s.max()),a_day=int(g.day_total.mean()),worst_day=int(g.day_total.max())) for k,g in D_.groupby("tol")}
json.dump(O,open("../out/messages.json","w"),indent=1); print(json.dumps(O,indent=1))
