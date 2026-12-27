"""D part 2: guards. (a) false alarms on real 6-hour marks; (b) damage left behind each guard; (c) cost of living with the guard on real history."""
from d import *
O={}
cb=pd.read_csv("/tmp/ext/coinbase_btcusd_1h.csv",parse_dates=["open_time"]).set_index("open_time").close; bn=pd.read_csv("/tmp/ext/binance_btcusdt_1h.csv",parse_dates=["open_time"]).set_index("open_time").close
for s in (cb,bn): s.index=s.index+pd.Timedelta("1h")
cb,bn=cb[cb.index<=END],bn[bn.index<=END]; idx,S,A=panel_h(); pf=pd.Series(A["c"][:,0],idx); t6=M.t6
V=pd.DataFrame(dict(coinbase=cb,binance=bn,contract=pf)).reindex(t6); print("missing marks since 2020",V["2020":].isna().sum().to_dict(),"of",len(V["2020":])); O["missing marks since 2020"]=V["2020":].isna().sum().to_dict()
W=V["2017-09-01":]; yr=lambda s:(s.index[-1]-s.index[0]).days/365
O["false alarms a year"]={}
for x in (.005,.01,.02,.03,.05):
    r={}
    for a,b in (("coinbase","binance"),("binance","contract"),("coinbase","contract")):
        q=(W[a]/W[b]-1).dropna(); hit=q.abs()>x; r[f"{a}/{b}"]=dict(per_year=float(hit.sum()/yr(q)),since2021=float(hit["2021":].sum()/4.5),days=int(pd.Series(q.index[hit].normalize()).nunique()),worst=float(100*q.abs().max()),when=str(q.abs().idxmax()))
    m=W.dropna().median(axis=1); z=W.dropna(); one=(z.div(m,axis=0)-1).abs()>x; r["any one from the median of three"]=dict(per_year=float(one.any(axis=1).sum()/yr(z)),since2021=float(one.any(axis=1)["2021":].sum()/4.5)); O["false alarms a year"][str(x)]=r; print(x,clean(r))
j6=pd.Series(M.r6,t6[1:])
for x in (.1,.15,.2,.3): h=(j6.abs()>x); O[f"jump filter {x}"]=dict(per_year=float(h["2015-10":].sum()/9.75),since2021=float(h["2021":].sum()/4.5),count=int(h["2015-10":].sum())); print("jump",x,O[f"jump filter {x}"])
st=pd.Series(np.diff(p)==0,t6[1:])["2015-10":]; O["identical price twice running, times"]=int(st.sum()); print("identical",int(st.sum()))
# (b)
def guarded(f,L,g,keep_dates=200):
    R=[]; F=0
    for d_,h in list(zip(dates,hrs))[:keep_dates]:
        i=4*d_+h; q=p.copy(); f(q,i); E=np.arange(i,min(i+L,n4-1)); fl=np.zeros(n4,bool)
        for m in E:
            prev=q[m-1] if not fl[m-1] else p[m-1]
            if g=="jump 15%": fl[m]=abs(q[m]/prev-1)>.15
            if g.startswith("two venues"): fl[m]=abs(q[m]/p[m]-1)>float(g.split()[-1][:-1])/100
            if g=="age": fl[m]=q[m]==q[m-1]
            if g=="age + jump": fl[m]=(q[m]==q[m-1]) or abs(q[m]/prev-1)>.15
        F+=fl[E].any(); q2=np.where(fl,p,q); mm=NS(**vars(M)); mm.p6=q2; w=btc_hold(mm)
        for m in E:
            if fl[m]: w[m]=w[m-1]
        r=account(M,dict(wb=w,wg=c0["wg"])).values; e=np.cumprod(1+r); j0=max(d_-bd-1,0); j=min(d_-bd+90,len(e)-1); R.append((100*((e[j]/e[j0])/(eb[j]/eb[j0])-1),0.))
    return summ(R)|dict(caught=F/keep_dates)
SEL=["frozen 24 h","frozen 72 h","false print x0.5","false print x0.9","false print x1.1","false print x10","clock 24 h late, 30 days","venue -10% for 24 h","venue +3% for 7 days"]
for g in ("none","jump 15%","age","age + jump","two venues 1%","two venues 2%","two venues 5%"):
    r={k:guarded(*J[k],g) for k in SEL}; O["guard "+g]=r; print(g,{k:(round(v["mean_abs"],3),round(v["worst"],1),round(v["caught"],2)) for k,v in r.items()},"average",round(np.mean([v["mean_abs"] for v in r.values()]),3),flush=True)
# (c) MINT run on each venue and on the median of the venues; and with the two-venue stop on real history
B={}
for nm,s in (("coinbase only",V.coinbase),("binance only",V.binance),("median of what is there",V.median(axis=1))):
    q=s.reindex(t6).copy(); q=q.where(q.notna(),pd.Series(p,t6)).values; mm=NS(**vars(M)); mm.p6=q; w=dict(wb=btc_hold(mm),wg=c0["wg"]); r=account(M,w); df=(r-base)["2020":]; ix=bidx(len(df),91,1000); B[nm]=dict(diff_pts=float(36500*df.mean()),se=float(36500*df.values[ix].mean(1).std())); print(nm,B[nm])
for x in (.01,.02):
    fl=((V.coinbase/V.binance-1).abs()>x).values; w=c0["wb"].copy(); 
    for m in np.flatnonzero(fl[:len(w)]): w[m]=w[m-1]
    r=account(M,dict(wb=w,wg=c0["wg"])); df=(r-base)["2018":]; ix=bidx(len(df),91,1000); B[f"stop when apart {x}"]=dict(diff_pts=float(36500*df.mean()),se=float(36500*df.values[ix].mean(1).std()),marks=int(fl.sum())); print(x,B[f"stop when apart {x}"])
O["real history"]=B; save("d_guards",O)
