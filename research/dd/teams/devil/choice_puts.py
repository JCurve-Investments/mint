from mine import *; import sys; sys.path.insert(0,"/home/user/mint/research/dd"); import dd; from math import erf,log,sqrt
X=pd.read_parquet(R+"dd/ideas.parquet"); b=pd.read_parquet(R+"dd/versions.parquet").MINT; c=cash(b.index).values; q=b.values; ix=b.index
MECH={"entry:STRETCH":"st","quant:STRETCH":"st","risk:CUSHION":"cu","quant:CUSHION":"cu","risk:ACCT-VOL":"vol","risk:MAXVOL":"vol","quant:BSC":"vol"}
def honest(X,mech=True,B=1000):
    out=b.copy(); L={}
    for y in range(2019,2026):
        k=(ix<f"{y}-01-01"); S={n:gain(X[n].values[k],b[k],B=B,c=c[k]) for n in X}; best={}
        for n,s in S.items():
            m=MECH.get(n,n) if mech else n
            if s["gain"]>0 and s["p"]<.2 and (m not in best or s["p"]<S[best[m]]["p"]): best[m]=n
        L[y]=list(best.values()); now=ix.year==y
        if L[y]: out[now]=X.loc[now,L[y]].mean(axis=1)
    return out,L
import importlib.util
sys.path.insert(0,"/home/user/mint/research/dd/teams/portfolio"); import cands as pc
Ma=dd.real("actual"); ba=dd.account(Ma,dd.mint(Ma)); pa=dd.account(Ma,pc.park(Ma)); print("PARK with real funding",gain(pa,ba),"with the constant 3% used in combine.py",gain(X["portfolio:FUNDING-PARK-X"],b))
Y=X.copy(); Y["portfolio:FUNDING-PARK-X"]=b+(pa-ba)
for nm,Z in(("as given",X),("park repaired",Y),("park dropped",X.drop(columns="portfolio:FUNDING-PARK-X"))):
    h,L=honest(Z); i=ix.year>=2019; print(nm,L); print("   2019 on",st(h[i]),st(b[i]),gain(h[i],b[i],c=c[i]),"full",gain(h,b))
for n,a in(("risk:ACCT-VOL",0),("risk:MAXVOL",0),("entry:SCALE2-RE",0),("entry:SPREAD",0),("risk:CONT",0)):
    k=root(lambda k:cagr(resize(q,c,k)),cagr(X[n])); print(n,st(X[n]),"MINT held smaller to the same return falls %.2f"%(100*mdd(resize(q,c,k))),"typical",[round(100*float(np.median(mdd(t))),1) for t in (X[n].values[bidx(len(q))],resize(q,c,k)[bidx(len(q))])])
s0=pc.book(cm=0.)[0].reindex(ix).fillna(0); sp=pc.book()[0].reindex(ix).fillna(0)
print("trend book free of trading cost added, 3%",gain(dd.account(M:=dd.real(),pc.trend_book(M,cm=0.)),b),"6%",gain(dd.account(M,pc.trend_book(M,target=.06,cm=0.)),b))
# puts
Nc=lambda x:.5*(1+erf(x/sqrt(2)))
def put(S,K,T,v): d=(log(S/K)+v*v*T/2)/(v*sqrt(T)); return K*Nc(-(d-v*sqrt(T)))-S*Nc(-d)
s=rawbtc(); d=s[s.index.hour==0]; W,_=btcbooks(s); w=W.mean(axis=1); w=w[w.index.hour==0]
sm=pd.read_parquet(R+"dd_portfolio/smile_BTC.parquet"); dv=pd.read_csv("/home/user/wt/ll06yn/research/timemachine/data/store/d_btc_dvol_1d.csv.gz"); print(dv.columns.tolist(),dv.iloc[0].tolist())
for nm,iv in(("fitted at-the-money",sm.atm.astype(float)),):
    o=[]
    for t,v in iv.dropna().items():
        if t in w.index and w[t]>0 and t+pd.Timedelta("30D") in d.index: S=d[t]; e=d[t+pd.Timedelta("30D")]/S; o.append((t,w[t],put(1,.9,30/365,v)-put(1,.7,30/365,v),max(.9-e,0)-max(.7-e,0),v))
    o=pd.DataFrame(o,columns="t w cost pay v".split()).set_index("t"); print(nm,len(o),"30-day 90/70 spread, flat smile, no fees: price %.2f%% payoff %.2f%% of Bitcoin; held-weighted loss a year of the account %.2f points"%(100*o.cost.mean(),100*o.pay.mean(),100*.5*((o.cost-o.pay)*o.w).sum()/30/ (len(iv.dropna())/365)))
    z=((o.cost-o.pay)).resample("30D").mean(); print("  30-day blocks mean loss %.2f%% error %.2f"%(100*z.mean(),100*z.std()/z.count()**.5))
