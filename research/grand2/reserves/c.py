"""Part C: catastrophe bond funds from events, payouts and a loss model."""
import sys; sys.path.insert(0,"/home/user/w/r/research/grand2/reserves")
from d_util import *
O={}
def repair(s,known,cand):                                             # cand: ex-days recognised by a one-day fall outside any event; known: published yearly totals
    d=get(s); r=d.r.fillna(0).copy(); fix={}
    for e in cand: e=T(e); fix[str(e.date())]=round(100*r[e],1); r[e]=0.
    for y,k in known.items():
        g=r[r.index.year==y]; ex=[T(e) for e in cand if T(e).year==y] or [g.index[g.index>=T(f"{y}-12-10")][0]]; miss=(1+k/100)/(1+g).prod()-1; r[ex[-1]]=(1+r[ex[-1]])*(1+miss)-1; fix[f"{y} rest"]=round(100*miss,2)
    return r,fix
sr,f1=repair("SRRIX",{2018:-6.14,2019:-4.47,2020:4.30,2021:-6.47,2022:5.10,2023:44.73,2024:33.14},["2014-07-24","2014-12-12","2015-12-10","2016-12-08","2023-12-15","2024-11-08"])
sh=pd.read_csv("/mnt/project-files/track3/track3_CATASTROPHE-SHRIX.csv",index_col=0,parse_dates=True).r; sh=sh[sh.index<"2025-07-01"]
# own repair of SHRIX as a check on track 3
s2,f2=repair("SHRIX",{2015:5.36,2016:6.72,2017:-3.22,2018:2.82},["2014-11-12","2015-11-13","2016-12-01"])
F={"SHRIX":s2-bill(s2.index),"SRRIX":sr-bill(sr.index)}
for s in ("XILSX","CBYYX"): r=get(s).r.dropna(); F[s]=r-bill(r.index)
F["SHRIX (track 3)"]=sh; Y=lambda x:{int(y):round(100*float((1+g).prod()-1),1) for y,g in x.groupby(x.index.year)}; O["repairs"]={"SRRIX":f1,"SHRIX":f2}
def hb(x):                                                            # 6-month blocks
    y=((x.index[-1]-x.index[0]).days+1)/365.25; B=x.groupby((x.index-x.index[0]).days//182).sum(); B=B.iloc[:-1]; m=100*x.sum()/y; se=100*B.std()/len(B)**.5*2; e=(1+x).cumprod(); return dict(extra=round(m,2),se=round(se,2),p=round(float(norm.sf(m/se)),3),fall=round(100*float((1-e/np.maximum(e.cummax(),1)).max()),1),years=round(y,1))
def glm(m):                                                           # Getmansky-Lo-Makarov MA(2) by least squares on the likelihood
    from scipy.optimize import minimize
    x=(m-m.mean()).values
    def nll(p):
        a=np.array([1.,p[0],p[1]]); a=a/a.sum(); e=np.zeros(len(x)+2)
        for t in range(len(x)): e[t+2]=(x[t]-a[1]*e[t+1]-a[2]*e[t])/a[0]
        return len(x)*np.log(np.mean(e[2:]**2))/2+len(x)*np.log(a[0]) if np.isfinite(e).all() else 1e9
    q=min((minimize(nll,s,method="Nelder-Mead") for s in ([.1,.05],[.4,.2],[0,0])),key=lambda z:z.fun).x; a=np.array([1,*q])/(1+q.sum()); e=np.zeros(len(x)+2)
    for t in range(len(x)): e[t+2]=(x[t]-a[1]*e[t+1]-a[2]*e[t])/a[0]
    return a,pd.Series(e[2:]+m.mean(),m.index)
for k,x in F.items():
    m=(1+x).groupby(x.index.to_period("M")).prod()-1; a,u=glm(m); ac=[round(float(m.autocorr(i)),2) for i in (1,2)]; eu=(1+u).cumprod(); O[k]=dict(all=hb(x),years_above_bills=Y(x),monthly_autocorrelation=ac,smoothing_weights=[round(float(z),2) for z in a],swing=round(100*float(m.std()*12**.5),2),swing_unsmoothed=round(100*float(u.std()*12**.5),2),sharpe=round(float(m.mean()/m.std()*12**.5),2),sharpe_unsmoothed=round(float(m.mean()/u.std()*12**.5),2),worst_month=round(100*float(m.min()),1),worst_month_unsmoothed=round(100*float(u.min()),1),fall_unsmoothed=round(100*float((1-eu/eu.cummax()).max()),1)); 
    for a_,z in (("without 2023-24",x[~x.index.year.isin([2023,2024])]),("2013-2022",x[:"2022"]),("2023 on",x["2023":])): O[k][a_]=round(36525*float(z.mean())*len(z)/max(((z.index[-1]-z.index[0]).days+1 if a_!="without 2023-24" else len(z)*365.25/(252 if "track" not in k else 365.25)),1),2) if len(z)>200 else None
    print(k,json.dumps(O[k]))
EV={"Harvey 2017":"2017-08-25","Irma, Maria 2017":"2017-09-10","Michael 2018":"2018-10-10","California fires 2018":"2018-11-08","Ida 2021":"2021-08-29","Ian 2022":"2022-09-28","Helene 2024":"2024-09-26","Milton 2024":"2024-10-09","Los Angeles fires 2025":"2025-01-07"}; O["events"]={}
for n,d in EV.items():
    O["events"][n]={}
    for k in ("SHRIX","SRRIX","XILSX","CBYYX"):
        x=F[k]; e=(1+x).cumprod(); i=e.index.searchsorted(T(d)-pd.Timedelta(days=9)); 
        if i<5: continue
        b=e.iloc[i]; w=e.iloc[i:][:T(d)+pd.Timedelta(days=60)]; g=e[:T(d)+pd.Timedelta(days=365)]; rec=e.iloc[i:][e.iloc[i:]>=b]; rec=rec[rec.index>w.idxmin()]
        O["events"][n][k]=dict(lowest_60d=round(100*float(w.min()/b-1),1),days_to_lowest=int((w.idxmin()-T(d)).days),after_year=round(100*float(g.iloc[-1]/b-1),1) if e.index[-1]>=T(d)+pd.Timedelta(days=365) else None,days_to_recover=int((rec.index[0]-T(d)).days) if len(rec) else None)
    print(n,O["events"][n])
# loss model: number of events Poisson, size Pareto with a floor and a cap
rng=np.random.default_rng(5); N=400000
def seasons(el=.0227,lam=.40,floor=.012,cap=.6,al=None):
    from scipy.optimize import brentq
    mean=lambda a:floor*a/(a-1)*(1-(floor/cap)**(a-1)) + floor**a*cap**(1-a)*0 + cap*(floor/cap)**a if abs(a-1)>1e-6 else floor*(1+np.log(cap/floor))
    a=brentq(lambda z:lam*mean(z)-el,.35,6); n=rng.poisson(lam,N); L=np.zeros(N)
    for j in range(1,n.max()+1): k=n>=j; L[k]=1-(1-L[k])*(1-np.minimum(floor*rng.random(k.sum())**(-1/a),cap))
    return L,a
O["loss model"]={}
for nm,kw in dict(middle={},many_small=dict(lam=.8,floor=.008),few_large=dict(lam=.2,floor=.02,cap=.8),riskier_fund=dict(el=.035)).items():
    L,a=seasons(**kw); O["loss model"][nm]=z=dict(power=round(a,2),mean=round(100*L.mean(),2),**{f"1 in {q}":round(100*float(np.quantile(L,1-1/q)),1) for q in (5,10,20,50,100)},chance_worst_of_23_years_below_7=round(float((L<.07).mean()**23),2)); print(nm,z)
L,_=seasons(); fee=.0177; O["forward"]={}
for nm,spread in (("low",.045),("middle",.055),("high",.065)):         # spread ABOVE expected loss on new bonds in 2025: 5.5 points; 3.5 to 3.7 times expected loss
    car=spread+.0227-fee-.0025; x=(1-L)*(1+car)-1; O["forward"][nm]=dict(extra_a_year=round(100*float(x.mean()),2),median=round(100*float(np.median(x)),2),swing=round(100*float(x.std()),2),sharpe=round(float(x.mean()/x.std()),2),worst_1_in_50=round(100*float(np.quantile(x,.02)),1),worst_1_in_100=round(100*float(np.quantile(x,.01)),1),**{f"chance above bills over {y} years":round(float(((1+x[:N//y*y].reshape(-1,y)).prod(1)>1).mean()),2) for y in (1,3,5,10)}); print(nm,O["forward"][nm])
# beside MINT
S=pd.read_csv(RUN+"b_daily.csv",index_col=0,parse_dates=True); D0=S.index; c=(tb0.reindex(D0,method="ffill")/365); cat=F["SHRIX"].reindex(D0).fillna(0); base=S["MINT + 200"]; import importlib
sys.path.insert(0,"/home/user/w/r/research/p226"); import bench as Z
def ln(x): e=(1+x).cumprod(); y=len(x)/365; return dict(ret=round(100*float(e.iloc[-1]**(1/y)-1),2),fall=round(100*float((1-e/np.maximum(e.cummax(),1)).max()),2),sharpe=round(float((x-c).mean()/(x-c).std()*365**.5),2))
O["beside MINT"]={}
for w in (0,.1,.2):
    x=.6*base+.4*c+w*cat; b0=.6*base+.4*c; g=Z.raw_gain(b0.values,x.values,L=182); O["beside MINT"][f"60% MINT+200, {int(100*w)}% catastrophe, {int(40-100*w)}% bills"]=ln(x)|dict(points=round(g["gain"],2),se=round(g["se"],2),since2022=round(36500*float((w*cat)["2022":].mean()),2),forward_points=round(w*O["forward"]["middle"]["extra_a_year"],2),worst_season_1_in_50=round(w*O["forward"]["middle"]["worst_1_in_50"],1)); print(w,O["beside MINT"][list(O["beside MINT"])[-1]])
mm=lambda s:(1+s).groupby(s.index.to_period("M")).prod()-1; O["link with MINT, months"]=round(float(mm(cat).corr(mm(S["MINT"]))),2); print(O["link with MINT, months"])
cat.to_csv(RUN+"cat.csv"); F["SHRIX"].to_csv(RUN+"shrix_excess.csv"); json.dump(O,open(OUT+"c.json","w"),indent=1)
