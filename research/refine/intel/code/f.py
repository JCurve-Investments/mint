"""F: on which days may the crash orders' cash sit in T-bills? Alarm decided at 00:00 from yesterday's data."""
from feat import *
z=np.load(D+"scores.npz"); d=pd.DatetimeIndex(z["d"]); S=list(z["S"]); G="/home/user/mint/research/grand3/crash/out/"
X=pd.read_csv(G+"daily_cd.csv",index_col=0,parse_dates=True); Z2=pd.read_csv(G+"daily_bo.csv",index_col=0,parse_dates=True); assert X.index.max()<END and Z2.index.max()<END; O={}
idx,_,A=panel_h(); c=A["c"]; h,l=A["h"],A["l"]; T0=idx.hour==0; pk=np.log(h/l)**2/(4*np.log(2)); mk=np.nanmean(pk,1); sc={}
f=pd.read_parquet(D+"fund.parquet"); f["d"]=pd.to_datetime(f.t.astype("int64"),unit="ms").dt.ceil("D"); F=f.groupby(["d","s"]).f.sum().unstack().mean(1).rolling(3).mean().reindex(d)
sc["range of 25 coins, last day"]=pd.Series(roll(mk[:,None],24)[T0,0],d); sc["Bitcoin range forecast"]=pd.Series(np.log(z["S2"][:,0]),d); sc["Bitcoin own swing"]=pd.Series(z["S1"][:,0],d); sc["funding"]=F; sc["range of 25 coins, last 4 h"]=pd.Series(roll(mk[:,None],4)[T0,0],d)
sc["range of coins or funding"]=sc["range of 25 coins, last day"].rolling(365,min_periods=60).rank(pct=True).combine(F.rolling(365,min_periods=60).rank(pct=True),np.maximum)
def ev(y,s,share,since="2021-01-01"):
    r=s.rolling(365,min_periods=60).rank(pct=True); q=r.rolling(365,min_periods=60).quantile(1-share).shift() if share<1 else 0; on=(r>1-share) if s.name!="max" else (s>q); on=on.reindex(y.index).fillna(True)[since:]; v=y[since:]; k=v.sum(); a=v[on].sum()/k; ix=bidx(len(v),91,1000); o=on.values.astype(float); vv=v.values; b=(vv*o)[ix].sum(1)/vv[ix].sum(1); sh=o[ix].mean(1); adv=b-sh
    r=np.random.default_rng(1); pl=[ (vv*np.roll(o,j)).sum()/k for j in r.integers(30,len(o)-30,1000)]
    return dict(ready=float(o.mean()),income_kept=float(a),se=float(b.std()),above_random=float(a-o.mean()),p_shift=float((np.array(pl)>=a).mean()),money_at_planning=float(.9*(a-1)+10*.029*(1-o.mean())),money_4pct=float(.9*(a-1)+.4*(1-o.mean())),switches=float(np.abs(np.diff(o)).sum()/len(o)*365))
for nm,y in (("fresh pairs",X.c_C),("coin contracts",X.d_C),("pairs 1-100",Z2.b_C)):
    y=y[:"2025-06-30"].dropna(); print(nm,"days with income",int((y!=0).sum()),"half of it from",int((y.sort_values(ascending=False).cumsum()<y.sum()/2).sum()+1),"days"); O[nm+" days"]=int((y!=0).sum())
    for k,s in sc.items():
        for sh in ((.5,) if nm!="fresh pairs" else (.25,.5,.75)): O[f"{nm}|{k}|{sh}"]=r=ev(y,s.rename("x"),sh); print(nm,k,sh,clean(r))
save("f",O)
