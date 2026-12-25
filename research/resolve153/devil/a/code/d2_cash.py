"""Devil A: where does best MINT's money sit, what do T-bills on truly idle money add, and the resting-order gain against MINT as recorded. Own code; funding from the store file."""
import gzip,csv,numpy as np,pandas as pd
R="/tmp/e8/raw/t3"; END=pd.Timestamp("2025-07-01"); LOW=.3541951600275804
X=pd.read_parquet(f"{R}/best.parquet").fillna(0); E=pd.read_parquet(f"{R}/exposure.parquet"); PX=pd.read_parquet(f"{R}/px.parquet"); ix=pd.date_range("2015-07-20","2025-06-29"); X=X.reindex(ix); hb=E.btc.reindex(ix).fillna(0); hg=E.gold.shift(1).reindex(ix).fillna(0); turn=E.btc_turn.reindex(ix).fillna(0)
a=pd.read_csv(f"{R}/dtb3.csv",index_col=0,parse_dates=True).iloc[:,0]; tb=(pd.to_numeric(a,errors="coerce").ffill().reindex(pd.date_range("2015-01-01","2025-06-30")).ffill().shift(1)-.25).clip(lower=0).reindex(ix)/36500    # known the day before, less .25% fee as MINT's gold half
F=pd.Series(0.,pd.date_range("2019-09-01","2025-06-30"))
with gzip.open("/home/user/wt/ll06yn/research/timemachine/data/store/b_btc_funding_8h_v.csv.gz","rt") as f:
    for r in csv.DictReader(f):
        t=pd.Timestamp(r["t"]).tz_localize(None) if "Z" not in r["t"] else pd.Timestamp(r["t"].replace("Z",""))
        if t<END+pd.Timedelta(hours=1): d=(t-pd.Timedelta(seconds=60)).normalize(); F[d]=F.get(d,0)+float(r["funding_rate_8h"])
F=F.reindex(ix)
def gain(new,base,s="2020-01-01",e="2025-06-29",L=91,B=4000):
    x,y=base[s:e].values,new[s:e].values; f=lambda x,y:36500*(y.mean(-1)/y.std(-1)*x.std(-1)-x.mean(-1)); n=len(x); k=n//L; q=np.random.default_rng(7).integers(0,n-L+1,(B,k)); j=(q[:,:,None]+np.arange(L)).reshape(B,-1); g=f(x[j],y[j]); return f"{f(x,y):+.2f} ({g.std():.2f})  raw {36500*(y-x).mean():+.2f}"
if __name__=="__main__":
    M=X.best; s="2020-01-01"; print("check parts add up:",float((.5*X.btc+.5*X.carry+.5*X.gold-M).abs().max()),"| carry equals .75*F*LOW-1% after May 2021:",float((X.carry-(.75*F*LOW-.01/365))["2021-06":].abs().max()),"| before:",(36500*X.carry["2020-01":"2021-04"]).unique()[:3])
    g=X.gold; own=PX.gold.shift(1).reindex(ix).fillna(0)*hg; res_=(g-own); irx=(1-hg)*tb; print("gold half less its price move, days with no trade, % a year:",round(36500*res_[res_.abs()<3e-4]["2023":].mean(),2)," idle gold money at T-bills would be",round(36500*irx["2023":].mean(),2),"-> already credited")
    y=ix.year; T=pd.DataFrame(dict(gold_held=.5*hg,gold_cash_ALREADY_in_bills=.5*(1-hg),coins_for_funding=pd.Series(.375,ix),margin_unpaid=pd.Series(.125,ix),btc_trend_size=.5*hb,trend_beyond_coins=.5*(hb-.75).clip(lower=0),bills_rate_pct=36500*tb,funding_pct=36500*F,recorded_carry_pct=36500*X.carry)); print((100*T.iloc[:,:6]).join(T.iloc[:,6:]).groupby(y).mean().round(1).to_string())
    print("Bitcoin trend turnover a year (share of its half):",round(turn[s:].mean()*365,1))
    alone=lambda extra: M-.5*X.carry+.5*hb*.03/365+.5*(1-hb)*tb-.5*turn*extra-.5*turn*.0001    # coins, rest of that half in bills; bills cost .01%
    J=lambda f:M-.5*X.carry+.5*hb*.03/365-.5*hb*F.fillna(.08/365)*f+.5*(.75*F.fillna(.08/365)*f-.01/365)                                       # one book on share f of real funding
    V={"margin 12.5% in bills (exchange must accept them)":M+.125*tb,"trend in coins, rest in bills, no extra fee":alone(0),"  same, coin fee +.05% a side":alone(.0005),"  same, coin fee +.10%":alone(.001),"  same, coin fee +.36% (Kraken list price)":alone(.0036)}
    for nm,v in V.items(): print(f"{nm:52s} 2020-25 {gain(v,M)} | 2022-25 {gain(v,M,'2022-01-01')} | 2015-25 {gain(v,M,'2015-07-20')}")
    for f in (LOW,.62,1.): print(f"coins+bills against ONE BOOK on {f:.2f} of real funding (both sides), fee +.05%: 2020-25 {gain(alone(.0005),J(f))} | 2022-25 {gain(alone(.0005),J(f),'2022-01-01')} | that book against recorded MINT {gain(J(f),M)}")
    r7=F.rolling(7).mean().shift(1)
    # bills or carry, whichever the last 7 days paid more (paid share f), decided weekly; trend always coins; funding only on money not in coins (1-h, short needs a quarter as margin)
    for f in (LOW,.62,1.):
        on=((.75*f*r7*365-.01)>tb*365).where(ix.dayofweek==0).ffill().fillna(False).astype(bool); fr=(1-hb); v=M-.5*X.carry+.5*hb*.03/365+.5*np.where(on,.75*fr*F.fillna(0)*f-fr*.01/365,fr*tb)-.5*turn*.0006; v=pd.Series(v,ix); print(f"coins + (bills or funding on the free part, {f:.2f} paid): {gain(v,M)}")
    ex=lambda v:36500*(v[s:]-tb[s:]).mean()/(v[s:].std()*365**.5*100); print("reward for risk ABOVE T-bills 2020-25: MINT",round(ex(M),2),"coins+bills",round(ex(alone(.0005)),2)); print("yearly gain of coins+bills (+.05%)",{int(k):round(100*float(q.sum()),2) for k,q in (alone(.0005)-M).groupby(y)})
    # resting orders
    S=PX.btc.reindex(ix); q=1.; to=[]; e=1.
    A="2020-07-01"
    # turnover of a hedged .75 position resized at a 10% band
    q=1.;n=0.
    for r in S[A:].fillna(0).values:
        q*=1+r
        if abs(q-1)>.1: n+=.75*abs(1/q-1)*q; q=1.
    yrs=len(S[A:])/365; to=n/yrs; print("resizing a year, share of the half:",round(to,2),"(theirs 1.227/.54=2.27)")
    mk,rs=to*.0054,to*.0027; adv=to*2*.00014; miss=to*.05*.0027
    print({k:round(100*v,2) for k,v in dict(recorded=.01,market=mk,resting=rs,bad_fills=adv,five_pct_unfilled_done_at_market=miss,resting_all_in=rs+adv+miss).items()})
    for nm,c in (("market",mk),("resting ideal",rs),("resting with bad fills and misses",rs+adv+miss),("same, bad fills three times worse",rs+3*adv+3*miss)): v=M+.5*(.01-c)/365; print(f"{nm}: against recorded MINT {gain(v,M,A)}")
