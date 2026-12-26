from own import *
M=mint(); T=tb(); P=px(); LOW=.3541951600275804; S0="2020-07-01"
f=pd.read_parquet(f"{RAW}/income/funding.parquet"); print(f.columns.tolist(), f.s.nunique()); f=f[f.s=="BTCUSDT"].copy(); f["u"]=pd.to_datetime(f.t,unit="s"); f=f[f.u<END]
print(f.u.min(),f.u.max(),len(f))
# two day conventions: settlement stamps 00,08,16 of day d, or the ones paid during day d (08,16,24)
A=f.groupby(f.u.dt.normalize()).f.sum(); B=f.groupby((f.u-pd.Timedelta(minutes=5)).dt.normalize()).f.sum()
for n,x in (("stamps in day",A),("paid by day end",B)):
    y=(.75*x*LOW-.01/365).reindex(M.index); d=(y-M.carry)[S0:"2025-06-29"]; print(n,"max diff to MINT carry part",float(d.abs().max()),"corr",float(y[S0:].corr(M.carry[S0:])))
F=A.reindex(M.index)
h=M.hb
for a,z in (("2020-07-01","2025-06-30"),("2020-01-01","2025-06-30"),("2020-07-01","2021-12-31"),("2022-01-01","2025-06-30"),("2023-01-01","2025-06-30"),("2025-01-01","2025-06-30")):
    q=F[a:z]; w=h[a:z]; print(a,z,"funding all days %.1f, weighted by holding %.1f, days any held %.1f, avg holding %.2f"%(36500*q.mean(),36500*(q*w).sum()/w.sum(),36500*q[w>0].mean(),w.mean()))
b=M.best[S0:]; hh=h[S0:]; F0=F[S0:].fillna(0)
show("trend pays funding x safety instead of 3%",b,b+.5*hh*(.03/365-F0*LOW)); show("trend pays funding in full (carry still x safety)",b,b+.5*hh*(.03/365-F0))
pb=b+.5*.75*F0*(1-LOW); show("paid funding both sides, against reported MINT",b,pb+.5*hh*(.03/365-F0))
show("trend held in SPOT: pays no funding, 3% charge dropped",b,b+.5*hh*.03/365); show("trend in spot charged the T-bill rate",b,b+.5*hh*(.03/365-T.reindex(b.index)))
print("trend-part money: spot need .5*h_btc avg/max",float((.5*hh).mean()),float((.5*hh).max()),"gold .5*h",float((.5*M.hg[S0:]).mean()),"carry .375; sum max",float((.5*hh+.5*M.hg[S0:]+.375).max()),"share of days over 1:",float((.5*hh+.5*M.hg[S0:]+.375>1).mean()))
# ---- FUNDING-PARK, own build. Basis from raw closes: perp and spot
pp=pd.read_parquet(f"{RAW}/income/perp.parquet"); pp=pp[pp.s=="BTCUSDT"].set_index("date").c; sp=pd.read_parquet(f"{RAW}/income/coins.parquet"); sp=sp[sp.s=="BTCUSDT"].set_index("date").c
BA=(sp.pct_change()-pp.pct_change()).reindex(F.index).fillna(0); print("basis % a yr",36500*BA[S0:].mean(),"sd",BA[S0:].std())
FF=A.reindex(pd.date_range(A.index[0],END-D)).fillna(0); t=T.reindex(FF.index); ba=BA.reindex(FF.index).fillna(0)
def park(low,cm=1.,late=0,idle=1.,basis=1.,free=0.):
    """idle: T-bill credit on the parked money as a share of the half; free: T-bill credit on the .25 the carry leaves unused while in funding"""
    x=FF*low; sig=(.75*x.rolling(7).mean()>t); on=sig[sig.index.dayofweek==6].reindex(FF.index).ffill().fillna(False).astype(float); w=on.shift(1+late).fillna(0)
    return w*(.75*(x+basis*ba)-.01/365+free*.25*t)+(1-w)*t*idle-w.diff().abs().fillna(0)*.75*.0015*cm, w
def base(low,free=0.): return .75*FF*low-.01/365+free*.25*t
for nm,low in (("safety",LOW),("paid",1.)):
    B0=b if low==LOW else pb
    for lab,kw,fr in (("as registered",{},0.),("doubled costs",dict(cm=2.),0.),("late",dict(late=1),0.),("T-bill credit only on the .75 money carry used",dict(idle=.75),0.),("idle .25 earns T-bills in both",dict(free=1.),1.),("parked cash earns nothing (as MINT's idle cash)",dict(idle=0.),0.)):
        r,w=park(low,**kw); show(f"PARK {nm}: {lab}",B0+(.5*.25*t[S0:] if fr else 0),B0+.5*(r-base(low))[S0:])
    print("   in funding share",float(w[S0:].mean()))
    show(f"{nm}: T-bills only on the idle .25",B0,B0+.5*.25*t[S0:])
    show(f"{nm}: always T-bills",B0,B0+.5*(t-base(low))[S0:]); show(f"{nm}: always T-bills on .75 only",B0,B0+.5*(.75*t-base(low))[S0:])
print("---- FUNDING-PARK like for like: T-bills on .75 only")
for nm,low,B0 in (("safety",LOW,b),("paid",1.,pb)):
    for lab,kw in (("plain",{}),("doubled costs",dict(cm=2.)),("late",dict(late=1))):
        r,w=park(low,idle=.75,**kw); n=B0+.5*(r-base(low))[S0:]; v=show(f"PARK .75 {nm} {lab}",B0,n)
        if lab=="plain": d=n*B0.std()/n.std()-B0; y=(100*d.groupby(d.index.year).sum()); by=y.idxmax(); q=B0.index.year!=by; print("   by year",y.round(2).to_dict(),"without",by,round(eq(B0[q],n[q]),2))
for lo in (.226,.354,.5,.7,1.): 
    r,w=park(lo,idle=.75); r1,_=park(lo); B0=b+.5*.75*F0*(lo-LOW); print("safety factor",lo,"PARK registered %+.2f, like for like %+.2f"%(eq(B0,B0+.5*(r1-base(lo))[S0:]),eq(B0,B0+.5*(r-base(lo))[S0:])))
