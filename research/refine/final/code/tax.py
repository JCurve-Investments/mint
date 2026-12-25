"""Hypothetical tax on a candidate: average cost per instrument on the 6-hour ledger; three cases, no country assumed."""
from lib import *
@njit(cache=True)
def _wins(p,sh,E,tol):
    """units change only when the position is off by more than tol of the account; returns taxed winnings by mark (in account money) and what is still open"""
    n=len(p); o=np.zeros(n); u=0.; a=0.
    for i in range(n):
        t=sh[i]*E[i]/p[i]
        if abs(t-u)*p[i]>tol*E[i] or (abs(sh[i])<1e-9 and abs(u)>0):
            if u*t<0 or abs(t)<abs(u):
                k=u if u*t<=0 else u-t; g=k*(p[i]-a); o[i]+=max(g,0.); 
                if u*t<0: a=p[i]
            elif t!=u: a=(u*a+(t-u)*p[i])/t
            u=t
    return o,max(u*(p[-1]-a),0.)
def net30(r,rate=.3):
    e=1.; c=0.
    for y,z in r.groupby(r.index.year): G=e*float((1+z).prod()-1)-c; c=max(-G,0.); e=e*float((1+z).prod())-rate*max(G,0.)
    return 100*(e**(365/len(r))-1)
def states(orig,rule_):
    B_=m1 if rule_=='M' else m2; f=dict(kap=.16,trig=.05,settle=1,fs=.0005,cfee=.0025,coll=2) if not orig else dict(flat=.125,coll=1,zone=0.,fp=.0005,fs=0.,gside=.0032,gfee=.004)
    return run(M3,B_['wb'],B_['wg'],every=24,off=0,**f)[0]
ST={}
def legs(name):
    """list of (price, share of the account) per mark, plus yearly taxed incomes of the sides as shares of the account"""
    w,k,kr,re,ca,_=SPEC[name]; mk=pd.date_range(A,pd.Timestamp(Z)+pd.Timedelta('18h'),freq='6h'); r=S[name][A:Z]
    if 'CORE' in name:
        H=CO; pb=np.repeat(M3.p6[:-1][::4],4); pb=pd.Series(M3.p6[:-1],M3.t6[:-1]).reindex(mk).values; l=[(pb,np.repeat(.3*H.wb_c[A:Z].values,4)),(gp(mk),np.repeat(.3*H.wg_c[A:Z].values,4))]
        op=H.res_open[A:Z]; leg=(re+.3*(1-H.wb_c[A:Z]))*op/2; day=pd.Series(M3.p6[:-1][::4],M3.days)[A:Z]; mth=day.index.to_period('M'); mv=(day.groupby(mth).last()/day.groupby(mth).first()-1).abs(); win=(leg.groupby(mth).mean()*mv); win.index=win.index.to_timestamp(); sd=[win.groupby(win.index.year).sum(),(ca*CAT[A:Z]).groupby(D[:len(r)].year).sum().clip(lower=0),(re*TB[A:Z]*(1-op)).groupby(r.index.year).sum()]
    else:
        kk=('Original' in name,k); 
        if kk not in ST: ST[kk]=states(*kk)
        o=ST[kk].reindex(mk); pb=pd.Series(M3.p6[1:],M3.t6[:-1]).reindex(mk).values; l=[(pb,w*o.coins.values),(pb,w*o.perp.values),(gp(mk),w*o.gold.values)]; fu=o.funding.groupby(mk.year).sum().clip(lower=0); it=o.interest.groupby(mk.year).sum(); sd=[w*fu,w*it]
        if w<1 and not kr: sd.append(((1-w)*TB[A:Z]).groupby(r.index.year).sum())
    if kr: sd.append((KC[A:Z].clip(lower=0)).groupby(r.index.year).sum())
    return mk,l,sum(x.reindex(range(2020,2026)).fillna(0) for x in sd)
def gp(mk): return pd.Series(M3.pg,M3.days).reindex(mk.normalize()).values
_,_,CO,_=FB.mixes()
def winners(name,cut=0.,rate=.3,adj=None):
    """growth a year after 30% on every winning sale. cut: points a year taken off the trend's income in proportion to its risk (planning level)"""
    mk,l,sd=legs(name); r=S[name][A:Z].copy(); n=len(r); w,k,*_=SPEC[name]
    if cut:
        vb=np.nan_to_num(btc_vol(M3)); vb=pd.Series(vb,M3.t6[:-1]).reindex(mk).values; vg=pd.Series(gold_vol(M3),M3.days).reindex(mk.normalize()).values/2
        nb=l[0][1]+l[1][1] if len(l)==3 else l[0][1]; ng=l[-1][1]; hit=(nb>1e-6)*nb*vb+ng*vg; lam=cut/100/365*n/hit.sum()                  # price moves lowered only while held
        db,dg=lam*vb*(nb>1e-6),lam*vg*(ng>1e-6); fb,fg=np.exp(-np.cumsum(db)),np.exp(-np.cumsum(dg)); l=[(p*(fg if j==len(l)-1 else fb),s) for j,(p,s) in enumerate(l)]; r=r-pd.Series((nb*db+ng*dg).reshape(-1,4).sum(1),r.index)
    e=(1+r).cumprod(); E=np.repeat(np.r_[1.,e.values[:-1]],4); T=np.zeros(len(mk))
    for p,s in l: x,u=_wins(p,s,E,.004); T+=x; T[-1]+=u
    t=pd.Series(T/E,mk).groupby(mk.year).sum()+sd; g=1.
    for y,z in r.groupby(r.index.year): g*=float((1+z).prod())*(1-rate*float(t[y])*.5*(1+1/float((1+z).prod())))     # the year's tax measured on the account of the time, paid at the year's end
    return 100*(g**(365/n)-1),100*(float((1+r).prod())**(365/n)-1),r
if __name__=='__main__':
    for n in SPEC: a,b,_=winners(n); print(n,'before',round(b,2),'net 30%',round(net30(S[n][A:Z]),2),'every win',round(a,2))
