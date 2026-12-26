"""Bets of MINT, MINT + 200-day, CORE, GROWTH on the 6-hour grid, and side incomes at the reviewed levels."""
from common import *
import base as FB
dly=FB.daily(); TB=dly['T-bills']; KC,RES,CAT=dly['crash orders cautious'],dly['fund reserve cautious'],dly['SHRIX cautious']     # crash: points on the account, its dollars earn no interest
xK=KC-.10*TB; xR=RES-TB; xC=CAT-TB                                                        # above T-bills: on the account (10% of it busy), and on own money
def level(x,lv): return x+(lv/36500-x.mean())                                           # same days, other yearly level
M3=real(.03); MA=real('actual'); m1=mint(M3); m2,_,_,_=FB.long200(M3)
def versus(x,b_,t=None,B=2000,fall=True,seed=11):
    """x against b_: same swing (b_ resized, extra money at T-bills) and same worst fall; 91-day blocks"""
    x,b_=x.align(b_,join='inner'); t=(TB if t is None else t).reindex(x.index).values; v,q=x.values-t,b_.values-t; k=v.std()/q.std(); d=v-k*q; J=cboot(len(d),B,seed=seed); z=36500*d[J].mean(1); g=36500*d.mean(); kf=solve(lambda k:mdd(t+k*q),mdd(t+v),.02,8)
    o=dict(plain=36500*float((v-q).mean()),same_swing=float(g),se=float(z.std()),p=float((z-z.mean()>=g).mean()),same_fall=100*float(cagr(t+v)-cagr(t+kf*q)))
    if fall:
        e=[]
        for j in J[:300]: kk=solve(lambda k:mdd(t[j]+k*q[j]),mdd(t[j]+v[j]),.02,8); e.append(100*(cagr(t[j]+v[j])-cagr(t[j]+kk*q[j])))
        o['same_fall_90']=[float(np.nanquantile(e,a)) for a in(.05,.95)]
    return o
