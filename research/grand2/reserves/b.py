"""Part B: MINT without a crypto exchange, one change at a time."""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=["/home/user/w/r/research/grand/review2","/home/user/w/r/research/p226"]
import engine as R, bench as Z, numpy as np, pandas as pd, json
from engine import btc,gld,ew,tbill,btc_hold,gold_hold,mint,DAYS
OUT="/home/user/w/r/research/grand2/reserves/out/"; RUN="/home/user/w/run/r2/reserves/"; T=pd.Timestamp; O={}
raw=pd.read_csv("/tmp/e8/raw/grand_reg/cb_BTC-USD.csv"); cb=pd.Series(raw.c.values,pd.to_datetime(raw.t+3600,unit="s",utc=True)).sort_index(); cb=cb[~cb.index.duplicated()&(cb.index<=T("2025-07-01",tz="UTC"))]
CAL=pd.date_range("2017-12-12","2025-06-30"); at=lambda h:pd.Series(cb.reindex(pd.DatetimeIndex(CAL+pd.Timedelta(hours=h)).tz_localize("America/New_York").tz_convert("UTC"),method="ffill",tolerance=pd.Timedelta("6h")).values,CAL).ffill()
SES=gld().index; SES=SES[SES>=CAL[0]]; tb=tbill(); wg=gold_hold(); W0=btc_hold(); W2=btc_hold(ma=200)
def book(sig,fill,trade_day,ma=0,target=.4,look=30,band=.2,cap=.85,dd=.15,half=.5):
    """decide on the 15:00 price, fill at 16:00, only on days when trading is possible. w[t] = holding after the close of t"""
    s,f=sig.values,fill.values; n=len(s); v=ew(np.r_[np.nan,s[1:]/s[:-1]-1])*365**.5; av=pd.Series(s).rolling(ma).mean().values if ma else None; h=0.; i=k=1.; H=np.zeros(n); b0=False
    for t in range(n):
        if t: i*=1+h*(f[t]/f[t-1]-1); k=max(k,i)
        if trade_day[t]:
            b=bool(ma and av[t]==av[t] and s[t]<av[t]); w=0.
            if t>=look and s[t]>s[t-look] and v[t]==v[t]: w=min(min(target/v[t],1.)*(.5 if b else 1.)*(half if i<(1-dd)*k else 1.),cap)
            if (w==0 and h>0) or abs(w-h)>band or (ma and b!=b0 and w!=h): h=w
            b0=b
        H[t]=h
    return pd.Series(H,sig.index),pd.Series(v/365**.5,sig.index)
def acct(w,v,idle,fee=.0025,mult=1.,gold=wg,px=None,cost0=.0005):
    """whole account by day; idle: daily return of the part of the Bitcoin half not in coin (Series), as in review2: halves and sizes put back daily"""
    p=(at(16) if px is None else px); r=p.pct_change().fillna(0); d=pd.date_range("2018-07-01","2025-06-30"); hp=w.shift(1).fillna(0); c=(cost0+.02*v.fillna(.04))*mult
    bh=(hp*r-hp*fee/365-(w-hp).abs()*c-(hp*r*(1-hp)).abs()*c+(1-hp)*idle.reindex(p.index).fillna(0)).reindex(d)
    g=gld(); cal=g.reindex(DAYS,method="ffill"); rg=cal.pct_change().fillna(0); pw=gold.shift(1).fillna(0); sg=pd.Series(ew(g.pct_change().values),g.index).reindex(DAYS,method="ffill"); cg=(.0032+.02*sg)*mult
    gh=(pw*rg-gold.diff().abs().fillna(0)*cg-(pw*rg*(1-pw)).abs()*cg+(1-pw)*np.maximum(tb-.0025/365,0)).reindex(d); sp=.25*(bh-gh).abs()*(c.reindex(d)*hp.reindex(d)+(cg*pw).reindex(d)); return .5*bh+.5*gh-sp
def pair_idle(w): hp=w.shift(1).fillna(0); return ((.75*(1-hp)*.03-.01)/365/(1-hp).clip(lower=.05))            # MINT's own hedged pair, written on the idle part
X=pd.read_pickle(RUN+"a.pkl"); resv={}
for k in ((50000,"today","a nano f settle"),(50000,"today","a nano"),(250000,"today","plain f settle"),(50000,"lived","plain f settle")): resv[k]=X[k].reindex(CAL).fillna(0.)
rA=resv[(50000,"today","a nano f settle")]; always=np.ones(len(CAL),bool); ses=CAL.isin(SES); bills=tb.reindex(CAL,method="ffill")
S={"MINT":mint(W0,wg),"MINT + 200":mint(W2,wg)}
for ma,nm in ((0,""),(200," + 200")):
    a,v=book(at(15),at(16),always,ma); b,v=book(at(15),at(16),ses,ma)
    S["1 fund, daily 16:00, MINT's pair"+nm]=acct(a,v,pair_idle(a)); S["2 share-market days only"+nm]=acct(b,v,pair_idle(b)); S["3 idle in T-bills"+nm]=acct(b,v,bills); S["4 idle in reserve A"+nm]=acct(b,v,bills+rA); S["4 at double cost"+nm]=acct(b,v,bills+X[(50000,"today","a nano cost x2")].reindex(CAL).fillna(0.),mult=2.); S["4 with $250k reserve"+nm]=acct(b,v,bills+resv[(250000,"today","plain f settle")])
    if not ma: wd=b; wa=a
    # one more hour late, and fill price one session late
    z,v2=book(at(15).shift(1).bfill(),at(16),ses,ma); S["3 signal a day old"+nm]=acct(z,v2,bills)
# remedy: four clocks in CME hours with micro futures (long pays the basis, all cash earns bills)
def four(ma=0,skip=True,cost0=.0008):
    b=btc(); p=b.values; idx=b.index; ny=idx.tz_localize("UTC").tz_convert("America/New_York"); wdn=ny.weekday; hr=ny.hour; op=~((wdn==5)|((wdn==4)&(hr>=17))|((wdn==6)&(hr<18))) if skip else np.ones(len(idx),bool); W=np.zeros((4,len(p)))
    for h in range(4):
        q=p[h::4]; ok=op[h::4]; n=len(q); v=ew(np.r_[np.nan,q[1:]/q[:-1]-1])*365**.5; av=pd.Series(q).rolling(ma).mean().values if ma else None; hh=0.; i=k=1.; H=np.zeros(n); b0=False
        for t in range(n):
            if t: i*=1+hh*(q[t]/q[t-1]-1); k=max(k,i)
            if ok[t]:
                be=bool(ma and av[t]==av[t] and q[t]<av[t]); w=0.
                if t>=30 and q[t]>q[t-30] and v[t]==v[t]: w=min(min(.4/v[t],1.)*(.5 if be else 1.)*(.5 if i<.85*k else 1.),.85)
                if (w==0 and hh>0) or abs(w-hh)>.2 or (ma and be!=b0 and w!=hh): hh=w
                b0=be
            H[t]=hh
        x=np.full(len(p),np.nan); x[h::4]=H; W[h]=pd.Series(x).ffill().fillna(0).values
    return W
sys.path.insert(0,"/home/user/w/r/research/grand2/reserves"); del sys.modules["engine"]; import real as A; P=A.panel("BTC"); ann=(P.b*365/P.dte.where(P.dte>=5)).rolling(5,min_periods=1).median().reindex(CAL).ffill().clip(-.1,.4)
def fut_acct(W,idle_extra=None,mult=1.,basis=True):
    m=mint(W,wg,parts=True,mult=mult); w=pd.Series(W.mean(0).reshape(len(DAYS),4).mean(1),DAYS); x=.5*((bills-(ann-bills*365)/365*w).reindex(DAYS)); y=m.drop(columns="b_pair").sum(axis=1)+x
    return y+(.5*((1-w)*idle_extra).reindex(DAYS).fillna(0) if idle_extra is not None else 0)
for ma,nm in ((0,""),(200," + 200")):
    f=four(ma); S["5 four clocks, CME hours, micro futures, bills"+nm]=fut_acct(f); S["5b same with reserve A"+nm]=fut_acct(f,rA); S["5c all hours (not possible)"+nm]=fut_acct(four(ma,False))
d0=pd.date_range("2020-01-01","2025-06-30"); c=tb.reindex(d0); S={k:v.reindex(d0) for k,v in S.items()}
S["60% MINT + bills"]=.6*S["MINT"]+.4*c
for k in ("MINT","4 idle in reserve A","5b same with reserve A"): S[f"60% [{k} + 200] + 40% reserve A"]=.6*S[k+" + 200"]+.4*(c+rA.reindex(d0))
S["60% [4 idle in reserve A + 200] + 40% bills"]=.6*S["4 idle in reserve A + 200"]+.4*c
def line(x,base,a="2020"):
    x,b,t=x[a:],base[a:],c[a:]; e=(1+x).cumprod(); y=len(x)/365; g=Z.gain((b-t).values,(x-t).values); raw=Z.raw_gain(b.values,x.values); return dict(ret=100*(e.iloc[-1]**(1/y)-1),fall=100*float((1-e/np.maximum(e.cummax(),1)).max()),sharpe=float((x-t).mean()/(x-t).std()*365**.5),gain_equal_risk=g["gain"],se=g["se"],lo=g["lo"],hi=g["hi"],raw_gain=raw["gain"],raw_se=raw["se"],years={int(k):round(100*float((1+g_).prod()-1),1) for k,g_ in x.groupby(x.index.year)})
for k,v in S.items():
    O[k]={a:line(v,S["MINT"],a) for a in ("2020","2022")}; o,q=O[k]["2020"],O[k]["2022"]; print(f"{k:52s} {o['ret']:5.1f} {o['fall']:5.1f} {o['sharpe']:5.2f} | gain {o['gain_equal_risk']:5.2f} ({o['se']:.2f}) [{o['lo']:.1f},{o['hi']:.1f}] raw {o['raw_gain']:5.2f} ({o['raw_se']:.2f}) | 2022+ {q['ret']:5.1f} {q['fall']:5.1f} {q['sharpe']:5.2f} {q['gain_equal_risk']:5.2f} ({q['se']:.2f})",o["years"])
# weekend: what happens between Friday 16:00 and Monday 16:00 while held
p16=at(16); r=np.log(p16).diff(); held=wd.shift(1).fillna(0); wk=pd.DataFrame(dict(r=r*held,out=(wa.shift(1)-held)*r)); wk["g"]=np.where(pd.Series(CAL.weekday,CAL).isin([5,6,0]),"Fri-Mon","weekday"); wk=wk["2020":]; O["weekend"]=dict(points_a_year_half_account={k:round(50*float(v.r.sum())/5.5,2) for k,v in wk.groupby("g")},worst_weekend_move_held=round(100*float((p16/p16.shift(3)-1)[(CAL.weekday==0)&(held>0)]["2020":].min()),1),lost_by_waiting_for_monday=round(50*float(wk.out.sum())/5.5,2)); print(O["weekend"])
# exchange failure
rng=np.random.default_rng(7); n=len(d0); B,Y,L=4000,10,91; st=rng.integers(0,n,(B,Y*365//L+1)); J=((st[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:Y*365]; U=rng.random(B); O["failure"]={}
SH={"MINT":.5,"60% MINT + bills":.3,"4 idle in reserve A":0.,"5b same with reserve A":0.,"60% [MINT + 200] + 40% reserve A":.3,"60% [4 idle in reserve A + 200] + 40% reserve A":0.,"60% [5b same with reserve A + 200] + 40% reserve A":0.}
for k,sh in SH.items():
    z0=np.log1p(S[k].values)[J].astype("f4"); O["failure"][k]={}
    for pr in (0.,.005,.01,.02):
        z=z0.copy()
        if pr and sh: t=np.floor(np.log(U)/np.log(1-pr/365)); h=t<Y*365; z[np.where(h)[0],t[h].astype(int)]+=np.log(1-sh)
        e=np.cumsum(z,1,dtype="f8"); pk=np.maximum(np.maximum.accumulate(e,1),0); f=100*(1-np.exp((e-pk).min(1))); O["failure"][k][f"{100*pr:g}%"]=dict(mean_growth=round(100*float(np.expm1(e[:,-1].mean()/Y)),2),average_cost=round(100*pr*sh,2),median_fall=round(float(np.median(f)),1),fall_above_15=round(float((f>15).mean()),3),fall_above_25=round(float((f>25).mean()),3))
    print(k,O["failure"][k])
json.dump(json.loads(json.dumps(O,default=float),parse_float=lambda x:round(float(x),3)),open(OUT+"b.json","w"),indent=1); pd.DataFrame(S).to_csv(RUN+"b_daily.csv"); wd.to_csv(RUN+"b_hold.csv")
# luck of the clock (added after the first run): step 3 with every tradable fund hour
Q={}
for h in range(10,17):
    a,v=book(at(h-1),at(h),ses); x=acct(a,v,bills,px=at(h)).reindex(d0); a2,v2=book(at(h-1),at(h),ses,200); x2=acct(a2,v2,bills,px=at(h)).reindex(d0); l,l2=line(x,S["MINT"]),line(x2,S["MINT"]); Q[h]={k:round(l[k],2) for k in("ret","fall","sharpe","gain_equal_risk")}|{"with200":{k:round(l2[k],2) for k in("ret","fall","sharpe")}}; print(h,Q[h])
ew_=sum(acct(*book(at(h-1),at(h),ses),bills,px=at(h)).reindex(d0) for h in (10,12,14,16))/4; Q["four books 10 12 14 16"]={k:round(v,2) for k,v in line(ew_,S["MINT"]).items() if k!="years"}; print(Q["four books 10 12 14 16"]); json.dump(Q,open(OUT+"b_clock.json","w"),indent=1)
