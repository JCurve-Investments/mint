"""Final assembly: checks of the fund-only reserve, MINT in an ordinary broker account, out/daily.csv."""
import io,contextlib,json
src=open("/home/user/w/r/research/grand2/reserves/b.py").read().split("S={\"MINT\":mint(W0,wg)")[0]
exec(src); import sys
del sys.modules["engine"]; sys.path.insert(0,"/home/user/w/r/research/grand2/reserves"); import real as A, g as GG; from d_util import get,bill
p=A.panel("BTC"); bt=get("BITI").r.reindex(p.index); j0=bt.dropna().index[1]; ds=np.r_[0,np.diff(p.index.values).astype("timedelta64[D]").astype(int)]; mod=-GG.futret(p)+bill(p.index)-.0095*ds/365; ok=(p.index<j0)|bt.notna().values; mix=mod.where(p.index<j0,bt)[ok]; q=p[ok]; st=A.signal(p); O={}
f=lambda M,l=1,**k:GG.go(q,A.lag(st,l)[ok],M,mix,now=True,**k)
for l in (1,2,3): r=f(20000,l); O[f"signal {l} sessions old"]=[A.stat(r),A.stat(r,"2022")]; print(l,O[f"signal {l} sessions old"])
r=f(20000,k=2.); O["cost x2, $50,000"]=[A.stat(r),A.stat(r,"2022")]; print("x2",O["cost x2, $50,000"])
r1=f(20000); O["years"]={int(y):round(100*float(x.sum()),2) for y,x in r1.groupby(r1.index.year)}; print(O["years"])
# separate check: real funds only, own few lines, one money unit, rates of return only
I=pd.read_csv(A.DD+"IBIT.csv",index_col=0,parse_dates=True).close; B=pd.read_csv(A.DD+"BITI.csv",index_col=0,parse_dates=True).adj; z=pd.concat([I,B],axis=1).dropna(); w=pd.Series(A.lag(st),p.index).reindex(z.index); t3=(A.panel("BTC").rf).reindex(z.index).ffill(); a=b=0.; cash=1.; path=[]
for i,d in enumerate(z.index):
    if i:
        a*=z.iloc[i,0]/z.iloc[i-1,0]; b*=z.iloc[i,1]/z.iloc[i-1,1]; cash*=1+t3.iloc[i-1]*(d-z.index[i-1]).days/365
    tot=a+b+cash
    if w.iloc[i] and (a==0 or abs(a-b)/tot>.05): c=.0005*(abs(tot/2-a)+abs(tot/2-b)); a=b=(tot-c)/2; cash=0.
    elif not w.iloc[i] and a: cash=(a+b)*(1-.0005)+cash; a=b=0.
    path.append(a+b+cash)
path=pd.Series(path,z.index); tb1=(1+t3.shift(1).fillna(0)*np.r_[0,np.diff(z.index.values).astype("timedelta64[D]").astype(int)]/365).cumprod(); y=(z.index[-1]-z.index[0]).days/365.25; O["separate check, real funds Jan 2024 to June 2025"]=dict(second_program=round(100*float(np.log(path.iloc[-1]/tb1.iloc[-1]))/y,2),first_program=A.stat(f(1e6)["2024-01-12":])["extra"]); print(O["separate check, real funds Jan 2024 to June 2025"])
# MINT in an ordinary broker account
c=tb.reindex(pd.date_range("2020-01-01","2025-06-30")); d0=c.index; M0,M2=(mint(W,wg).reindex(d0) for W in (W0,W2)); ff=lambda k:GG.go(q,A.lag(st)[ok],20000,mix,now=True,k=0.,band=0.)-k*(GG.go(q,A.lag(st)[ok],20000,mix,now=True,k=0.)-f(20000)); G=ff(1).reindex(CAL).fillna(0.);   # carry less cost, drift between resets left out (amendment 6)
S={"MINT":M0,"MINT + 200":M2,"60% MINT + bills":.6*M0+.4*c}
nano=pd.read_pickle(RUN+"a.pkl")[(50000,"today","a nano f settle")].reindex(CAL).fillna(0.)
for ma,nm in ((0,""),(200," + 200")):
    a,v=book(at(15),at(16),ses,ma); S["broker MINT 16:00"+nm]=acct(a,v,bills+G).reindex(d0); S["broker MINT 16:00, x2"+nm]=acct(a,v,bills+ff(2).reindex(CAL).fillna(0.),mult=2.).reindex(d0)
    S["broker MINT four hours"+nm]=sum(acct(*book(at(h-1),at(h),ses,ma),bills+G,px=at(h)) for h in (10,12,14,16)).reindex(d0)/4
cat=pd.read_csv("/mnt/project-files/track3/track3_CATASTROPHE-SHRIX.csv",index_col=0,parse_dates=True).r.reindex(d0).fillna(0.); R=c+G.reindex(d0)
for b in ("MINT + 200","broker MINT 16:00 + 200","broker MINT four hours + 200"):
    S[f"60% {b} + 40% fund reserve"]=.6*S[b]+.4*R; S[f"60% {b} + 40% bills"]=.6*S[b]+.4*c; S[f"60% {b} + 30% reserve + 10% catastrophe"]=.6*S[b]+.3*R+.1*(c+cat)
def line(x,base,a="2020"):
    x,b,t=x[a:],base[a:],c[a:]; e=(1+x).cumprod(); y=len(x)/365; g=Z.gain((b-t).values,(x-t).values); return dict(ret=100*(e.iloc[-1]**(1/y)-1),fall=100*float((1-e/np.maximum(e.cummax(),1)).max()),sharpe=float((x-t).mean()/(x-t).std()*365**.5),gain=g["gain"],se=g["se"],lo=g["lo"],years={int(k):round(100*float((1+g_).prod()-1),1) for k,g_ in x.groupby(x.index.year)})
O["accounts"]={}
for k,v in S.items():
    base=S["MINT"]; o,w2=line(v,base),line(v,base,"2022"); O["accounts"][k]={"2020":o,"2022":w2}; print(f"{k:62s} {o['ret']:5.1f} {o['fall']:5.1f} {o['sharpe']:5.2f} gain {o['gain']:5.2f} ({o['se']:.2f}) lo {o['lo']:.1f} | 2022+ {w2['ret']:5.1f} {w2['fall']:5.1f} {w2['sharpe']:5.2f} {w2['gain']:5.2f} ({w2['se']:.2f})",o["years"])
for b in ("MINT + 200","broker MINT 16:00 + 200"): q=Z.raw_gain(S[f"60% {b} + 40% bills"].values,S[f"60% {b} + 40% fund reserve"].values); q2=Z.raw_gain(S[f"60% {b} + 40% bills"]["2022":].values,S[f"60% {b} + 40% fund reserve"]["2022":].values); O["reserve over bills on whole account, "+b]=[q,q2]; print(b,q,q2)
D=pd.DataFrame({"mint_regulated":S["broker MINT 16:00"],"mint_regulated_200":S["broker MINT 16:00 + 200"],"mint_regulated_four_hours_200":S["broker MINT four hours + 200"],"reserve_contracts_50k":c+nano.reindex(d0),"reserve_funds_50k":R,"catastrophe_fund":c+cat,"tbill":c}); D.index.name="date"; assert D.index.max()<T("2025-07-01") and not D.isna().any().any(); D.round(8).to_csv(OUT+"daily.csv")
for k in D: print(k,round(100*(float((1+D[k]).prod())**(365/len(D))-1),2),round(100*float((1-(1+D[k]).cumprod()/(1+D[k]).cumprod().cummax()).max()),2))
O["links, months"]=((1+pd.concat([S["MINT"].rename("MINT"),D],axis=1)).groupby(d0.to_period("M")).prod()-1).drop(columns="tbill").corr().round(2).to_dict(); print(O["links, months"]["MINT"])
json.dump(json.loads(json.dumps(O,default=float),parse_float=lambda x:round(float(x),3)),open(OUT+"final.json","w"),indent=1)
