"""Part 4: order timing on Binance coin minutes, January 2020 to June 2025."""
from p1 import *; import glob
from scipy.stats import norm
D=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{RAW}/refine_cost/k1/*.parquet"))]); T0=int(pd.Timestamp("2020-01-01").timestamp()//60); T1=int(END.timestamp()//60); D=D[(D.t>=T0)&(D.t<T1)].drop_duplicates("t").set_index("t").reindex(np.arange(T0,T1)); assert len(D)==T1-T0
miss=D.o.isna().mean(); vol=D.q.fillna(0).values; D["c"]=D.c.ffill(); D["o"]=D.o.fillna(D.c); D["h"]=D.h.fillna(D.c); D["l"]=D.l.fillna(D.c); assert not D[list("ohlc")].isna().any().any(); o=np.r_[D.o.values,D.c.values[-1]]; h,l,cl=D.h.values,D.l.values,D.c.values; O=dict(missing_minutes=miss)
M=real(.03); c=mint(M); wb=c["wb"]; m=((M.t6[:-1]-pd.Timestamp("1970-01-01"))//pd.Timedelta("1min")).values.astype(int)-T0; dw=np.diff(wb,prepend=0); on=btc_sig(M)>0; ok=(m>=60)&(m<len(cl)-120); mk,dq,sig=m[ok],dw[ok],on[ok]; y=len(cl)/525600; day=mk//1440
cs=np.r_[0,np.cumsum(o)]
def px(m,kind,n): return o[m+n] if kind=="late" else (cs[m+n]-cs[m])/n
def stat(z,w,dd):
    """yearly points of the account paid more than at the decision price (+ = dearer); day clusters"""
    s=pd.Series(w*z).groupby(dd).sum().values; return s.sum()*100/y, s.std(ddof=1)*len(s)**.5*100/y
R=[]
for sel,nm in ((dq!=0,"all"),(dq>0,"buys"),(dq<0,"sells"),((dq!=0)&(mk//1440>=731),"since 2022")):
    for kind,n in (("late",1),("late",5),("late",15),("late",30),("late",60),("late",120),("slice",15),("slice",30),("slice",60)):
        z=np.sign(dq[sel])*(px(mk[sel],kind,n)/o[mk[sel]]-1); w=.5*np.abs(dq[sel]); a,b=stat(z,w,day[sel]); a,b=(a*5.4954/3.4932,b*5.4954/3.4932) if nm=="since 2022" else (a,b)
        R.append(dict(orders=nm,kind=kind,minutes=n,n=int(sel.sum()),cost_pts=a,se=b,p=2*norm.sf(abs(a/b)),per_order_pct=100*np.average(z,weights=w),sd_order_pct=100*z.std())); 
R=pd.DataFrame(R); print(R.round(4).to_string()); O["orders"]=R.to_dict("records")
# power: every mark while the trend is on, price after the mark (what a buyer who waits pays)
for kind,n in (("late",15),("late",60),("slice",30),("slice",60)):
    z=(px(mk[sig],kind,n)/o[mk[sig]]-1); g=pd.Series(z).groupby(day[sig]).mean(); O[f"trend_on_{kind}{n}"]=dict(mean_pct=100*g.mean(),se=100*g.std()/len(g)**.5,n=len(z)); print(kind,n,clean(O[f"trend_on_{kind}{n}"]))
# hour of the day: minute range, Abdi-Ranaldo spread, volume in the first 15 minutes after each hour
t=np.arange(len(cl)); hr=(t//60)%24; first=(t%60)<15; eta=(np.log(h)+np.log(l))/2; lc=np.log(cl); ar=np.zeros(len(cl)); ar[:-1]=4*(lc[:-1]-eta[:-1])*(lc[:-1]-eta[1:]); rg=np.log(h/l); r1=np.r_[0,np.diff(lc)]; nz=np.r_[1,r1[:-1]]; roll=-4*np.r_[r1[1:],0]*r1
H=pd.DataFrame(dict(h=hr[first],range_bp=1e4*rg[first],abs1m_bp=1e4*np.abs(r1[first]),ar=ar[first],roll=roll[first],usd_m=vol[first]/1e6)).groupby("h").mean(); H["ar_bp"]=1e4*np.sqrt(H.ar.clip(0)); H["roll_bp"]=1e4*np.sqrt(H.roll.clip(0)); print(H.round(3).T.to_string()); O["hours"]=H.to_dict("index")
rank={int(q):dict(range=int(H.range_bp.rank()[q]),volume=int(H.usd_m.rank()[q])) for q in (0,6,12,18)}; O["rank_of_24"]=rank; print(rank)
# scheduled news
import re
rd=lambda r:pd.DatetimeIndex([x for x in open(f"{RAW}/refine_cost/rel{r}.txt").read().split() if re.fullmatch(r"\d{4}-\d\d-\d\d",x) and "2020-01-01"<=x<"2025-07-01"])
fo=sorted({x[8:16] for f in ("fomc","fomc20") for x in re.findall(r"monetary20\d{6}a",open(f"{RAW}/refine_cost/{f}.html").read())}); un={"20200303","20200315","20200323","20200331","20200827"}; fo=pd.DatetimeIndex([x for x in fo if "20200101"<=x<"20250701" and x not in un])
utc=lambda d,tm:((d+pd.Timedelta(tm)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)-pd.Timestamp("1970-01-01"))//pd.Timedelta("1min")
ev=dict(fed=np.array(utc(fo,"14h"))-T0,cpi=np.array(utc(rd(10),"8h30min"))-T0,jobs=np.array(utc(rd(50),"8h30min"))-T0); mods={}
for n,e in ev.items():
    ctrl=np.concatenate([e+1440*j for j in (-14,-7,7,14)]); ctrl=ctrl[(ctrl>200)&(ctrl<len(cl)-200)]; ctrl=ctrl[~np.isin(ctrl,np.concatenate(list(ev.values())))]
    f=lambda x,a,b:100*np.sqrt(np.mean((o[x+b]/o[x+a]-1)**2)); q={f"rms_{a}_{b}":[f(e,a,b),f(ctrl,a,b)] for a,b in ((-30,0),(0,1),(0,5),(0,15),(0,60),(15,30),(60,90))}; q["range_first_minute_bp"]=[1e4*rg[e].mean(),1e4*rg[ctrl].mean()]
    near=[int(((mk[dq!=0]-x>=0)&(mk[dq!=0]-x<60)).any()) for x in e]; at=np.isin(mk[dq!=0],e).sum(); q|=dict(n=len(e),on_a_mark=int(np.isin(e,mk).sum()),orders_exactly_at=int(at),orders_within_60_after=int(sum(near)),orders_in_60_before=int(sum(((x-mk[dq!=0]>0)&(x-mk[dq!=0]<=60)).any() for x in e))); O[n]=q; print(n,clean(q))
# moving the 18:00 order off a Fed minute: MINT's own orders and all summer Fed marks
e=ev["fed"][np.isin(ev["fed"],mk)]
for s in (-15,-5,5,15,30,60): z=100*(o[e+s]/o[e]-1); O[f"fed_shift{s}"]=dict(mean=z.mean(),se=z.std(ddof=1)/len(z)**.5,sd=z.std(ddof=1),n=len(z)); print("fed 18:00 moved",s,"min",clean(O[f"fed_shift{s}"]))
x=e[np.isin(e,mk[dq!=0])]; print("fed orders",len(x),"share of turnover",np.abs(dq[np.isin(mk,x)]).sum()/np.abs(dq).sum()); O["fed_order_turnover_share"]=np.abs(dq[np.isin(mk,x)]).sum()/np.abs(dq).sum()
json.dump(clean(O),open(f"{OUT}/p4.json","w"))
