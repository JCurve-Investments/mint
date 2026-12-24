"""Everything reported about the frozen rule, for any block. Usage: final.py FROM TO"""
import sys
from adapt import *
a,b_=sys.argv[1],sys.argv[2];ms=months(a,b_);T=atgt(24,12,.3,None,'rank',0);BAND=1.;R={}
def day(o,c='n'): return o[c].groupby(o.index.floor('D')).sum()
def full(o):
    x=day(o);r=stat(o);r.update(gross_ann=float(o.g.mean()*876000),cost_ann=float(o.c.mean()*876000),turn_day=float(o.to.mean()*24),gross_exposure=float(o.gross.mean()),worst_day=float(x.min()*100),by_year={str(y):{k:round(v,2) for k,v in stat(q).items()} for y,q in o.groupby(o.index.year)},by_halfyear={str(y)[:7]:round(float(q.n.sum()*100),2) for y,q in o.groupby(pd.Grouper(freq='6MS'))})
    return {k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()}
keep=[];o=mrun(ms,T,band=BAND,keep=keep);R['MAIN resting orders, 2 bp fee']=full(o);R['fills']=dict(o.attrs)
x=day(o);v=x.to_numpy();n=len(v);rng=np.random.default_rng(1);B=5;nb_=int(np.ceil(n/B));bs=[]
c=v-v.mean()
for i in range(20000):
    s=rng.integers(0,n,nb_);bs.append(np.take(c,(s[:,None]+np.arange(B))%n).ravel()[:n].mean())
R['p one-sided (5-day blocks)']=float((np.sum(np.array(bs)>=v.mean())+1)/20001);R['mean %/yr +- se']=[float(v.mean()*36500),float(np.std(bs)*36500)]
R['without best 5 days, %/yr']=float(np.sort(v)[:-5].sum()/n*36500);R['without worst 5 days']=float(np.sort(v)[5:].sum()/n*36500)
pc={};gp={g:0. for g in('1-10','11-30','31-60','61-100')};gg=dict(gp);sidep={'long':0.,'short':0.};net=0
for m,PN,W,X in keep:
    d=get(m);p=PN.sum(0)
    for s,q in zip(d['syms'],p): pc[s]=pc.get(s,0)+float(q)
    for g,(l,h) in zip(gp,((1,10),(11,30),(31,60),(61,100))): i=(d['rank']>=l)&(d['rank']<=h);gp[g]+=float(p[i].sum());gg[g]+=float(np.abs(W[:,i]).sum())
    sidep['long']+=float(PN[W>0].sum());sidep['short']+=float(PN[W<0].sum())
z=sorted(pc.items(),key=lambda t:-t[1]);R['best contracts (% of capital)']=[(s,round(q*100,2)) for s,q in z[:5]];R['worst contracts']=[(s,round(q*100,2)) for s,q in z[-5:]];tot=sum(pc.values())
R['without best 3 contracts, %/yr']=float((tot-sum(q for _,q in z[:3]))/n*36500);R['contracts traded / earning']=[len(z),sum(q>0 for _,q in z)]
R['by size group: % a year on capital, and on what it holds']={g:[round(gp[g]/n*36500,2),round(gp[g]/max(gg[g],1e-9)*876000,2)] for g in gp};R['by side, % a year']={k:round(q/n*36500,2) for k,q in sidep.items()}
bt=o.btc.groupby(o.index.floor('D')).sum();M=pd.read_csv('/home/user/w/run/front/candidate_daily.csv',index_col=0,parse_dates=True).MINT
R['corr BTC']=float(x.corr(bt));R['corr MINT']=float(pd.concat([x,M],axis=1).dropna().corr().iloc[0,1])
R['corr BTC on the 5% worst BTC days, mean strategy day %']=float(x[bt<=bt.quantile(.05)].mean()*100)
print(json.dumps(R,indent=1),flush=True)
V={'double cost (4 bp fee + 1 bp slip)':dict(mk=.0005),'top tier maker 0 (not available to a small account)':dict(mk=0.),'orders 10 bp deeper':dict(off=.001),'rest taken after 30 min':dict(taker_after=6)}
for k,kw in V.items(): q=mrun(ms,T,band=BAND,**kw);R[k]=full(q)
def dl(h):
    def f(m,d):
        w=T(m,d);w=np.vstack([np.full((h,w.shape[1]),np.nan),w[:-h]]);return w
    return f
for h in(1,6): R[f'signal {h} h late']=full(mrun(ms,dl(h),band=BAND))
def sh(m,d):
    rng=np.random.default_rng(int(m.replace('-','')));w=T(m,d);return w[:,rng.permutation(w.shape[1])]
R['SKILL-FREE copy: contracts shuffled each month']=full(mrun(ms,sh,band=BAND))
R['taker 5 bp + half spread']=full(run(ms,T,band=BAND));R['taker double']=full(run(ms,T,band=BAND,fee=.001,spread=2.));R['taker top tier 1.7 bp (not available to a small account)']=full(run(ms,T,band=BAND,fee=.00017))
q=run(ms,T,band=BAND);R['taker break-even all-in cost per side, bp']=float(q.g.sum()/q.to.sum()*1e4);R['resting break-even fee per side, bp']=float(o.g.sum()/o.to.sum()*1e4)
f_=mrun(ms,mk(SG['Pmix_all'],'rank',0),band=.5);R['runner-up fixed weights Pmix_all ex0 b.5, resting']=full(f_)
# capacity: square-root impact on every order, gross target 1 x account
cap={}
for A in(1e4,1e5,1e6,5e6):
    im=0.;pt=[]
    for m,PN,W,X in keep:
        d=get(m);sig=d['vd']*288**.5;im+=float((X*sig*np.sqrt(X*A/d['adv'])).sum());pt.append(np.quantile((X*A/(d['adv']/24))[X>0],.95))
    cap[f'${A:,.0f}']=dict(impact_cost_pct_year=round(im/n*36500,2),net_after_impact=round(R['MAIN resting orders, 2 bp fee']['ann']-im/n*36500,2),order_share_of_hour_volume_p95=round(float(np.mean(pt)),5))
R['capacity']=cap
json.dump(R,open(OUT+f'final_{a}_{b_}.json','w'),indent=1);x.to_csv(OUT+f'daily_{a}_{b_}.csv',header=['net'])
print(json.dumps({k:R[k] for k in list(R)[14:]},indent=0))
