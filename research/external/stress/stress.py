"""Scenario engine: the same shock laid on every day's real positions of every account. Loss = share of the account (positive = loss)."""
import json, sys
from model import *
MM=.01; ETHB=1.2; OUT=R+"stress/"; FEE=.0015
def V(s,c): return s[c].values if c in s else 0.
def shock(s,g=0.,hi=None,ge=None,he=None,gg=0.,adl=None,late=False,pooled=False,only=None):
    """Bitcoin ends g away after touching hi on the way (ether ge, he; gold gg). adl: shorts closed at that move. late: broker collateral cannot arrive.
    Returns (gain at the exchange, gain elsewhere), both as shares of the account."""
    hi=np.maximum(g,0.) if hi is None else np.maximum(hi,np.maximum(g,0.)); ge=np.maximum(ETHB*g,-.98) if ge is None else ge; he=np.maximum(ETHB*hi,ge) if he is None else np.maximum(he,np.maximum(ge,0))
    ex=np.zeros(len(s)); P=[("m",g,hi),("rb",g,hi),("re",ge,he)]
    if pooled: tot=sum(V(s,"cash_"+k)+.95*V(s,"coin_"+k)*(1+h)+V(s,"perp_"+k)*h-MM*abs(V(s,"perp_"+k))*(1+h) for k,_,h in P)
    for k,x,h in P:
        n,c,q=V(s,"perp_"+k),V(s,"cash_"+k),V(s,"coin_"+k); end=np.where(n<0,np.maximum(x,adl if adl is not None else -1.),x); pnl=n*end
        dead=(tot<0) if pooled else (n<0)&(c+n*h<MM*abs(n)*(1+h))
        pnl=np.where(dead|((n>0)&(c+n*x<0)),-c,pnl); ex=ex+pnl+q*x
    f=V(s,"fut"); m=V(s,"fut_margin"); call=(f<0)&(m+f*hi<.4*-f*(1+hi)); fp=np.where(call,f*hi+(0 if late else -f*(hi-g))-.003*-f,f*g)     # on a call both legs are cut, unless the coins cannot be moved
    out=fp+V(s,"fund_b")*g-V(s,"fund_short")*np.minimum(g,1.)+V(s,"gold")*gg+V(s,"coin_out")*g
    return ex,out
def eqx(s): return sum(V(s,c) for c in EXCH)
def lost(s,rec,drop=0.):
    """exchange fails: (1-rec) of everything there is gone; coins kept elsewhere lose their hedge while the price falls by drop"""
    return (1-rec)*eqx(s)+V(s,"coin_out")*drop
def funding(s,rate,days,res_days=7):
    """yearly rate paid by shorts. Reserves leave after a week (their own rule), MINT's pair stays."""
    return -(V(s,"perp_m")*days+(V(s,"perp_rb")+V(s,"perp_re")+V(s,"fut")-V(s,"fund_short"))*min(days,res_days))*rate/365
def margin_up(s,need_ex,need_f):
    L=0.
    for k in ("m","rb","re"):
        n=np.maximum(-V(s,"perp_"+k),0); c=V(s,"cash_"+k); L=L+np.where(c<need_ex*n,FEE*np.maximum(n-(c+n)/(1+need_ex),0),0.)
    n=-V(s,"fut"); m=V(s,"fut_margin"); return L+np.where(m<need_f*n,FEE*np.maximum(n-(m+n)/(1+need_f),0),0.)
def stable(s,x):
    """dollar coin loses x: a short paid in that coin loses x of its size as well as x of the margin, until the margin is gone"""
    L=0.
    for k in ("m","rb","re"):
        n,c=V(s,"perp_"+k),V(s,"cash_"+k); up=1/(1-x)-1; dead=(n<0)&(c+n*up<MM*abs(n)*(1+up)); L=L+np.where(dead,c,np.minimum(c*x-n*x,c+0*n))
    return L
def bitcoin_gross(s): return sum(abs(V(s,c)) for c in ("coin_m","perp_m","coin_rb","perp_rb","coin_re","perp_re","coin_out"))
def G_(s,k): g=.9**k-1; return -sum(shock(s,g))+10*FEE*.5*bitcoin_gross(s)+10*.0005*(V(s,"fund_b")+V(s,"fund_short")+abs(V(s,"fut")))
def pairs(s): return sum(V(s,c) for c in ("coin_rb","cash_rb","coin_re","cash_re"))+2*V(s,"fund_short")+2*abs(V(s,"fut"))
def chain(s,**k):
    ex,out=shock(s,.7*.8-1,gg=-.05,adl=-.2,**k); return -(ex+out)+.83*np.maximum(eqx(s)+ex,0)
def real_moves(M):
    """for every day and horizon: end move and highest and lowest hourly price on the way, Bitcoin and ether, and gold's end move"""
    h=M["D"]["coinbase"]; t=pd.date_range("2020-01-01","2025-07-01",freq="h"); c=h.close.copy(); c.index+=pd.Timedelta(hours=1); c=c.reindex(t,method="ffill").values; hh=h.high.reindex(t).values; ll=h.low.reindex(t).values
    e=M["C"]["ETHUSDT","spot"]; e=e.set_axis(e.index.tz_localize(None)); ec=e.close.shift(1,freq="D"); T=pd.date_range("2020-01-01","2025-07-01"); ec=ec.reindex(T,method="ffill").values; eh=M["C"]["ETHUSDT","perp"]; eh=eh.set_axis(eh.index.tz_localize(None)).high.reindex(T).values
    gc=M["D"]["gold"].reindex(pd.date_range("2019-12-01","2025-06-30")).ffill().shift(1,freq="D").reindex(T).values; A={}
    for n in (1,3,7,14):
        i=np.arange(N); j=np.minimum(i+n,N); p0=c[i*24]; up=np.fmax.reduce([hh[np.minimum(i*24+x,j*24-1)] for x in range(n*24)]); dn=np.fmin.reduce([ll[np.minimum(i*24+x,j*24-1)] for x in range(n*24)]); eu=np.fmax.reduce([eh[np.minimum(i+x,j-1)] for x in range(n)])
        A[n]=dict(g=c[j*24]/p0-1,hi=np.maximum(up/p0-1,0),lo=dn/p0-1,g1=c[np.minimum(i+1,N)*24]/p0-1,ge=ec[j]/ec[i]-1,he=np.maximum(eu/ec[i]-1,0),gg=gc[j]/gc[i]-1)
    return A
def frozen(s,m,stop=None,halve=False,pooled=False):
    g=m["g"]; L=-sum(shock(s,g,m["hi"],m["ge"],m["he"],m["gg"],pooled=pooled)); x=np.maximum(V(s,"coin_m")+V(s,"coin_out")+V(s,"perp_m"),0) if eqx(s).max()>0 else np.maximum(V(s,"fund_b")-V(s,"fund_short"),0)
    if stop: L=L+np.where(m["lo"]<=-stop,x*(g+stop+.005),0)
    if halve: L=L+.5*x*(g-m["g1"])+.5*x*.001
    return L
def scen(s,RM,share=1.,stop=None,halve=False,pooled=False):
    """all scenarios for one account: dict id -> loss for every day. share: part of the exchange money hit by one failure."""
    k=dict(pooled=pooled); L=lambda *a,**b:-sum(shock(s,*a,**{**k,**b})); x=np.maximum(V(s,"coin_m")+V(s,"coin_out")+V(s,"perp_m"),0)
    sec=s[[c for c in SEC if c in s]]; m14=RM[14]
    o=dict(A1=lost(s,0.,.1)*share,A2=lost(s,.17,.1)*share,A3=lost(s,.604,.1)*share,A4=lost(s,1.,.1)*share,A5=0*eqx(s),
      B1=-(sec.fund_b-sec.fund_short+s.fut).values*m14["g"]-sec.gold.values*m14["gg"],B2=.05*sec.sum(axis=1).values,B3=.63*V(s,"fut_margin")+.1*abs(V(s,"fut")),B4=.1*abs(V(s,"fut")),
      C1=.2*V(s,"fund_b"),C2=1.*V(s,"fund_b"),D1=funding(s,.174,28),D2=funding(s,.524,28),E1=margin_up(s,.2,.8),E2=margin_up(s,.3,1.2),
      F1=L(-.2),F2=L(-.3),F3=L(-.5),F4=L(.2),F5=L(.3),F6=.1*V(s,"gold"),G1=G_(s,1),G2=G_(s,2),G3=G_(s,3),
      I1=frozen(s,RM[1],stop,False,pooled),I2=frozen(s,RM[3],stop,halve,pooled),I3=frozen(s,RM[7],stop,halve,pooled),
      J1=L(0.,.4,late=True),J2=L(.4,.4,late=True),K1=L(-.3,adl=-.2),L1=stable(s,.12),L2=stable(s,.93),
      M1=L(-.2,gg=-.1)+funding(s,.524,28)+.02*pairs(s),N1=chain(s,**k))
    if stop:
        for i,g in (("G2",.9**2-1),("G3",.9**3-1)):
            if g<-stop: o[i]=o[i]+x*(g+stop+.05)
    return {a:np.broadcast_to(np.asarray(b,float),(N,)) for a,b in o.items()}
NAMES=dict(A1="Exchange fails, nothing back",A2="Exchange fails, 17% back (Mt. Gox)",A3="Exchange fails, 60% back (Celsius)",A4="Exchange fails, paid in full in dollars after 2.3 years (FTX)",A5="Exchange robbed but pays (Bybit)",B1="Securities broker fails, frozen 14 days (Lehman)",B2="Securities broker fails, 5% missing",B3="Futures broker fails, 37% back (Peregrine)",B4="Futures broker fails, all back after 2.4 years (MF Global)",C1="Fund custodian loses 20% of coins",C2="Fund custodian loses all coins",D1="Funding -17% a year for 4 weeks",D2="Funding -52% a year for 4 weeks",E1="Margin demands doubled",E2="Margin demands tripled",F1="Bitcoin gap -20%",F2="Bitcoin gap -30%",F3="Bitcoin gap -50%",F4="Bitcoin gap +20%",F5="Bitcoin gap +30%",F6="Gold -10%",G1="No liquidity, out after 1 day",G2="No liquidity, out after 2 days",G3="No liquidity, out after 3 days",I1="Frozen 1 day",I2="Frozen 3 days",I3="Frozen 7 days",J1="Collateral late: +40%, short closed, price returns",J2="Collateral late: +40%, short closed, price stays",K1="Auto-deleveraging, Bitcoin -30%",L1="Stablecoin at .88 (USDC)",L2="Stablecoin at .07 (UST)",M1="All strategies lose at once",N1="Chain: crash, outage, exchange failure",H1="5% of orders fail (points a year)",H2="20% of orders fail (points a year)",H3="One book misses its exit for a week")
DOC=set("A2 A3 A4 A5 B1 B3 B4 F6 L1 L2".split()); OWN=set("D1 I1 I2 I3 H3".split())
RATE=dict(A1=.0025,A2=.0025,A3=.0025,A4=.0025,B1=.002,B2=.0005,B3=.001,B4=.001,C1=.001,C2=.0002,L1=.02,L2=.001,K1=.05,I1=2.,I2=.3,I3=.05,E2=.1,D1=.1,D2=.03,J1=.02,F2=.02,G2=.05)   # chance a year, all assumed (PLAN 4)
def replay(M,which="L",a="2015-10-01"):
    b=M[which][3]; b=b[a:"2025-06-30"]; r=M["b"][{"A":"best_mint","L":"rule200"}[which]][a:"2025-06-30"]; W=b[["w0","w1","w2","w3"]].values; st=b.step.values; day=b.index.normalize(); nd=len(r); D={}
    for p in (0.,.05,.2):
        rng=np.random.default_rng(11); d=np.zeros((200,len(st)))
        for k in range(4):
            T=W[k::4,k]; ok=rng.random((200,len(T)))>=p; ok[:,0]=True; last=np.maximum.accumulate(np.where(ok,np.arange(len(T)),0),1); d+=np.pad(np.repeat(T[last]-T,4,axis=1),((0,0),(k,0)))[:,:len(st)]
        x=.5*(d/4*st).reshape(200,-1,4).sum(2); g=M[which][2]; gw=g.w.reindex(r.index).values; gr=g.r.reindex(r.index).values; ok=rng.random((200,nd))>=p; ok[:,0]=True; last=np.maximum.accumulate(np.where(ok,np.arange(nd),0),1); x+=.5*(gw[last]-gw)*gr
        z=r.values+x; gg=100*(np.exp(np.log1p(z).mean(1)*365)-1); fl=np.array([fall(q) for q in z]); D[p]=dict(cost=growth(r)-gg.mean(),cost_worst=growth(r)-gg.min(),fall=np.median(fl),fall_worst=fl.max(),fall_tested=fall(r))
    ex=[]                                                       # one book keeps its size for a day or a week after an exit
    for k in range(4):
        T=W[k::4,k]; P=b.P.values[k::4]; i=np.flatnonzero((np.diff(T)<0))+1; ex+=[[-.125*(T[j-1]-T[j])*(P[min(j+n,len(P)-1)]/P[j]-1) for n in (1,7)] for j in i]
    D["exit"]=100*np.array(ex).max(0); return D
def stops(M,which,x,a="2015-10-01",slip=.005):
    """each book leaves a resting stop x below its last decision price; hit on an hourly low; back in at its next decision. Daily change of the account's return."""
    b=M[which][3][a:"2025-06-30"]; h=M["D"]["coinbase"]; t=pd.date_range(b.index[0],b.index[-1]+pd.Timedelta(hours=29),freq="h"); lo=h.low.reindex(t).values; op=h.open.reindex(t).values; P=b.P.values; W=b[["w0","w1","w2","w3"]].values; out=np.zeros(len(b)); hits=0
    for k in range(4):
        i=np.arange(k,len(P)-4,4); w=W[i,k]; H=i[:,None]*6+np.arange(24); s=P[i]*(1-x); hit=(lo[H]<=s[:,None])&(w>0)[:,None]; any_=hit.any(1); f=hit.argmax(1); o=op[H][np.arange(len(i)),f]; fill=np.minimum(s,np.where(np.isnan(o),s,o))*(1-slip); w2=W[i+4,k]; c=.0008+.02*b.vol.values[i]
        out[i]+=np.where(any_,.125*(w*(fill-P[i+4])/P[i]-c*(w+np.where(w2>0,w2,-w))),0); hits+=int(any_.sum())
    d=pd.Series(out,b.index); return d.groupby(d.index.normalize()).sum(),hits
def tests():
    ok={}; Z=pd.DataFrame(0.,range(N),COLS); near=lambda a,b,t=1e-9:bool(np.allclose(a,b,atol=t))
    h=Z.copy(); h.coin_m=.375; h.cash_m=.125; h.perp_m=-.375; h.gold=.5
    ok["full hedge, small moves cost nothing"]=all(near(sum(shock(h,g)),0) for g in (-.5,-.2,.2,.3)); r=(1/3-MM)/(1+MM); ok["liquidation at the hand price"]=near(sum(shock(h,0.,r-1e-6)),0) and near(sum(shock(h,0.,r+1e-6)),-.125)
    ok["short gone, price stays up 40%: +.375*.4-.125"]=near(sum(shock(h,.4)),.025); ok["pooled margin survives +100%"]=near(sum(shock(h,1.,pooled=True)),0)
    ok["exchange gone = everything there"]=near(lost(h,0.),.5) and near(lost(h,.6),.2); ok["stablecoin -12% on a full hedge = 12% of the pair"]=near(stable(h,.12),.06); ok["stablecoin -93%: margin only"]=near(stable(h,.93),.125)
    ok["auto-deleveraging: 10% of the coins"]=near(-sum(shock(h,-.3,adl=-.2)),.0375); ok["chain by hand"]=near(chain(h),.375*.44-.375*.2+.025+.83*(.5-.375*.44+.375*.2)); ok["funding by hand"]=near(funding(h,.365,10),.375*.01)
    z=dict(g=np.zeros(N),hi=np.zeros(N),lo=np.zeros(N),g1=np.zeros(N),ge=np.zeros(N),he=np.zeros(N),gg=np.zeros(N)); ok["no move while frozen, no loss"]=near(frozen(h,z),0)
    f=Z.copy(); f.fund_b=.2; f.fund_short=.2; f.bills=.6; ok["fund pair neutral"]=near(sum(shock(f,-.4)),0) and near(sum(shock(f,.4)),0); l=Z.copy(); l.fund_b=.3; l.bills=.7; ok["plain long loses its size"]=near(sum(shock(l,-.5)),-.15); return ok
def rec(L,g): return np.log(1/(1-min(max(L,0),.999)))/np.log(1+g/100)
if __name__=="__main__":
    T=tests(); print(T); assert all(T.values()); M=build(); RM=real_moves(M); rows=[]; H={k:replay(M,k) for k in "AL"}; print({k:v for k,v in H.items()}); assert abs(H["L"][0.]["cost"])<1e-9
    size={a:("any" if "$" not in a else a.split()[-1]) for a in M["S"]}
    for a,s in M["S"].items():
        g=growth(M["r"][a]); r=M["r"][a]; v=(1+r).cumprod(); under=(v/v.cummax()).values
        for i,L in scen(s,RM).items(): rows.append(dict(id=i,scenario=NAMES[i],account=a,loss_avg=100*L.mean(),loss_p95=100*np.quantile(L,.95),loss_worst=100*L.max(),fall_with_history=100*(1-(under*(1-L)).min()),years_past_growth=rec(L.max(),g),years_at_14=rec(L.max(),14),source="documented" if i in DOC else "own data" if i in OWN else "assumed"))
        w="A" if a[0] in "16" else "L"; m=1. if a[0]=="1" else .6; e=H[w]; note="" if a[0]!="5" else " (four-book figures used as stand-in)"
        for i,p in (("H1",.05),("H2",.2)): rows.append(dict(id=i,scenario=NAMES[i]+note,account=a,loss_avg=m*e[p]["cost"],loss_p95=np.nan,loss_worst=m*e[p]["cost_worst"],fall_with_history=m*e[p]["fall_worst"],years_past_growth=np.nan,years_at_14=np.nan,source="assumed"))
        rows.append(dict(id="H3",scenario=NAMES["H3"],account=a,loss_avg=np.nan,loss_p95=np.nan,loss_worst=m*e["exit"][1]*(4 if a[0]=="5" else 1),fall_with_history=np.nan,years_past_growth=np.nan,years_at_14=np.nan,source="own data"))
    Q=pd.DataFrame(rows).round(2); Q.to_csv(OUT+"scenarios.csv",index=False)
    short={a:a[0]+(a.split("$")[1] if "$" in a else "") for a in M["S"]}; Q["a"]=Q.account.map(short); print(Q.pivot(index="id",columns="a",values="loss_avg").join(Q.pivot(index="id",columns="a",values="loss_worst"),rsuffix="_W").to_string())
    # when is margin for the net short really needed?
    s=M["S"]["1 Best MINT"]; n=-s.perp_m; need=(s.cash_m/n.clip(lower=1e-9)-MM)/(1+MM); ne=dict(days_net_short=100*(n>0).mean(),days_full_short=100*(n>=.374).mean(),rise_that_closes_full_short=100*((1/3-MM)/(1+MM)),average_short=100*n.clip(lower=0).mean())
    ne["days_day_high_would_close"]=int((RM[1]["hi"]>need).sum()); ne["weeks_high_would_close_if_not_refilled"]=int((RM[7]["hi"]>need).sum()); ne["biggest_24h_rise_on_full_short_days"]=100*float(RM[1]["hi"][(n>=.374)].max()); ne["biggest_7d_rise_on_full_short_days"]=100*float(RM[7]["hi"][(n>=.374)].max())
    s2=M["S"]["2 60% + crypto reserve"]
    for k,x in (("rb","hi"),("re","he")): q=-s2["perp_"+k]; nd=(s2["cash_"+k]/q.clip(lower=1e-9)-MM)/(1+MM); ne["reserve_days_closed_"+k]=int(((q>0)&(RM[1][x]>nd)).sum()); ne["reserve_smallest_rise_that_closes_"+k]=100*float(nd[q>0].min()); ne["reserve_weeks_closed_"+k]=int(((q>0)&(RM[7][x]>nd)).sum())
    net=-(s2.perp_m+s2.perp_rb+s2.perp_re); ne["account2_gross_short_when_reserve_open"]=100*float((-(s2.perp_m.clip(upper=0)+s2.perp_rb+s2.perp_re))[pairs(s2)>0].mean()); ne["account2_net_short_when_reserve_open"]=100*float(net[pairs(s2)>0].mean()); ne["account2_net_short_max"]=100*float(net.max())
    print(ne); json.dump(dict(tests=T,margin=ne,missed_orders={k:{str(a):({c:round(float(d),2) for c,d in b.items()} if isinstance(b,dict) else [round(float(q),2) for q in b]) for a,b in v.items()} for k,v in H.items()}),open(OUT+"checks.json","w"),indent=1,default=float)
