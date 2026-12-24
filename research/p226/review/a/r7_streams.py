from own import *
Y=lambda s:pd.read_csv(f"{RAW}/early/y_{s}.csv",index_col=0,parse_dates=True)
S,B=Y("SPY"),Y("TLT"); T=tb(); cal=lambda s:s.reindex(pd.date_range(s.index[0],END-D)).fillna(0)
def alone(n,s): 
    q=s["2015-07-20":]; print(f"   {n}: %/yr {36500*s.mean():.2f} sharpe all {s.mean()/s.std()*365**.5:.2f} since 2015 {q.mean()/q.std()*365**.5:.2f}")
# month end
d=pd.concat([S.adj,B.adj],axis=1).dropna(); d.columns=["s","b"]; r=d.pct_change()
def me(k=4,late=0,cost=.0003,sig_late=0):
    pos=np.zeros(len(d)); tr=[]; mo=d.index.to_period("M"); e=np.flatnonzero(mo[1:]!=mo[:-1])
    for a,z in zip(e[:-1],e[1:]):          # a = last session of the month before, z = last session of this month
        i=z-k; x=(d.s.iloc[i-sig_late]/d.s.iloc[a]-1)-(d.b.iloc[i-sig_late]/d.b.iloc[a]-1); q=np.sign(x); pos[i+1+late:z+1]=q; tr.append((d.index[z],q*((d.b.iloc[z]/d.b.iloc[i+late])-(d.s.iloc[z]/d.s.iloc[i+late]))-4*cost))
    w=pd.Series(pos,d.index); g=w*(r.b-r.s); turn=w.diff().abs().fillna(0); return cal(g-turn*2*cost), pd.Series(dict(tr))
for lab,kw in (("plain",{}),("doubled cost",dict(cost=.0006)),("late",dict(late=1)),("signal one session earlier, same trade",dict(sig_late=1))):
    s,t=me(**kw); m,n,w=stream(s); show(f"V2-MONTHEND {lab}",m,n)
    if lab=="plain": alone("alone",s); print("   per month %.2f%% (%.2f) n=%d; money used %.2f; last month in sample is an incomplete one? %s"%(100*t.mean(),100*t.std()/len(t)**.5,len(t),w.mean(),t.index[-1].date()))
# before the Fed
f=pd.read_csv("/home/user/wt/ll06yn/research/timemachine/data/store/e_fomc_release.csv.gz"); f=f[f.t<"2025-07-01"]; fd=pd.DatetimeIndex(sorted(set(pd.to_datetime(f.t.str[:19]).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()))); print("Fed dates",len(fd),"since 2015-07",(fd>="2015-07-20").sum(), "weekday spread",np.bincount(fd.weekday), "emergency 2020:",[str(x.date()) for x in fd if x.year==2020])
print(f.columns.tolist()); 
on=(S.o/S.c.shift(1)-1)["2000-02-01":]; gap=pd.Series(on.index,on.index).diff().dt.days.fillna(1)
def pf(cost=.0003,shift=0):
    h=on.index.isin(fd) if not shift else on.index.isin(on.index[np.clip(on.index.searchsorted(fd)+shift,0,len(on)-1)]); return cal((on-T.reindex(on.index)*gap-2*cost)*h)
for lab,kw in (("plain",{}),("doubled cost",dict(cost=.0006)),("night one session earlier",dict(shift=-1)),("night after",dict(shift=1))):
    s=pf(**kw); m,n,w=stream(s); show(f"V2-PREFED {lab}",m,n); 
    if lab=="plain": alone("alone",s); print("   money used avg %.2f max %.2f; on event nights %.2f"%(w.mean(),w.max(),w[w.index.isin(fd)].mean()), "event mean %.3f%%"%(100*s[s!=0].mean()))
sc=[x for x in fd if str(x.date()) not in ("2020-03-03","2020-03-15","2020-03-16","2020-03-23")]
s=cal((on-T.reindex(on.index)*gap-.0006)*on.index.isin(sc)); m,n,w=stream(s); show("V2-PREFED scheduled meetings only",m,n)
