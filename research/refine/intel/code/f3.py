"""F cycle 3: same average cash, all of it on alarm days; risk beside it. Income scaled to the planning level: .9 a year at 10 points after .27 idle interest, so 1.17 before."""
from feat import *
G="/home/user/mint/research/grand3/crash/out/"; Z=pd.read_csv(G+"daily_bo.csv",index_col=0,parse_dates=True); Y=pd.read_csv(G+"daily_cd.csv",index_col=0,parse_dates=True); O={}
idx,S,A=panel_h(); T0=idx.hour==0; new=pd.Series(roll(np.nanmean(np.log(A["h"]/A["l"])**2/(4*np.log(2)),1)[:,None],24)[T0,0],idx[T0]); f=pd.read_parquet(D+"fund.parquet"); f["d"]=pd.to_datetime(f.t.astype("int64"),unit="ms").dt.ceil("D"); F=f.groupby(["d","s"]).f.sum().unstack().mean(1).rolling(3).mean(); rk=lambda s:s.rolling(365,min_periods=60).rank(pct=True); al={"range":rk(new)>.5,"funding":rk(F)>.5,"range or funding":(rk(new)>.5)|(rk(F)>.5)}
for nm,y in (("fresh pairs",Y.c_C),("coin contracts",Y.d_C),("pairs 1-100",Z.b_C)):
    y=y["2021":"2025-06-30"]; k=1.17/(100*y.mean()*365)   # .9 a year is after .27 of idle interest
    for bill in (.029,.04):
        for an,on in al.items():
            o=on.shift(1).reindex(y.index).fillna(True).values.astype(float); sh=o.mean(); tr=np.abs(np.diff(o)).sum()/len(o)*365
            for form,c in (("always 10",np.full(len(y),10.)),("10 on alarm days",10*o),("same average, on alarm days",10*o/sh),("always, that size",np.full(len(y),10/sh))):
                x=100*k*y.values*c/10; cost=bill*c.mean(); fail=.01*c.mean(); mv=np.abs(np.diff(c)).sum()/len(y)*365*.0001*1; r=dict(income=x.mean()*365,interest_lost=cost,failure_1pct=fail,moving=mv,net=x.mean()*365-cost-fail-mv,sharpe=x.mean()/x.std()*365**.5,worst_day=x.min(),most_cash=c.max()); O[f"{nm}|{bill}|{an}|{form}"]=r
                if bill==.029: print(nm,an,form,clean(r))
    # paired error of net gain, 91-day blocks
        for an in al:
            o=al[an].shift(1).reindex(y.index).fillna(True).values.astype(float); sh=o.mean(); v=100*k*y.values; ix=bidx(len(v),91,1000); dif=lambda c:(v*(c/10-1)-bill*(c-10)/365-.01*(c-10)/365); 
            for form,c in (("10 on alarm days",10*o),("same average, on alarm days",10*o/sh)): e=dif(c); m=e[ix].mean(1)*365-np.abs(np.diff(c)).sum()/len(v)*365*.0001; O[f"gain {nm}|{bill}|{an}|{form}"]=q=dict(gain=e.mean()*365-np.abs(np.diff(c)).sum()/len(v)*365*.0001,se=m.std(),lo=np.quantile(m,.05)); print("  GAIN",nm,bill,an,form,clean(q))
save("f3",O)
