"""Attacks on the history claims: luck control for the length table and 97%; what the 200-day rule really does."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): 
    import hist as X
from hist import *
P0_=P.copy(); rng=np.random.default_rng(11); d=np.log(P[1:]/P[:-1]).reshape(-1,4)
def stat(P_):
    r=P_[1:]/P_[:-1]-1; HH=np.zeros((4,N)); C=HH.copy()
    for h in range(4):
        o=onebook(P_[:-1][h::4]); u=lambda y:np.concatenate([np.zeros(h),np.repeat(y,4)])[:N]; HH[h]=u(o['H']); C[h]=.125*np.abs(np.diff(HH[h],prepend=0))*(.0008+.02*np.nan_to_num(u(o['v']),nan=.04))
    g=.125*HH*r; L=[(z-x)/4 for x,z in spells(HH.max(0)>0) if z>4*s0]; p=np.array([100*(g[:,x:z].sum()-C[:,x:min(z+1,N)].sum()) for x,z in spells(HH.max(0)>0) if z>4*s0]); L=np.array(L); t=np.sort(p)[::-1]
    return len(p),(p>0).mean(),p.sum(),p[L<30].sum(),p[L>=30].sum(),t[:10].sum(),(p[p<0]).sum()
print('real',np.round(stat(P),2)); S=np.array([stat(np.exp(np.r_[np.log(P[0]),np.log(P[0])+np.cumsum(d[rng.permutation(len(d))].ravel())])) for _ in range(60)])
print('shuffled days, drift kept: mean',S.mean(0).round(2),'sd',S.std(0).round(2)); print('shuffled: under-30 total negative in',(S[:,3]<0).mean(),'30+ positive in',(S[:,4]>0).mean(),'ten best over net, median',np.median(S[:,5]/S[:,2]).round(2),'| share of shuffles with ten best >= real',(S[:,5]>=stat(P)[5]).mean())
x,z=ep[0]; k=slice(x,4*s0); print('points of first episode before 1 Oct 2015',(100*(pnl[:,k].sum()-cost[:,k].sum())).round(2))
def parts(**k):
    b=books(**k); Z=b['sig']*b['z']; l=np.where(b['low']>0,.5,1); q=np.where(b['br']>0,.5,1); return dict(brake_on_share=(b['br']*b['sig'])[:,4*s0:].mean().round(3),held=(50*(b['H'].mean(0)*r6)[4*s0:].sum()).round(1),cost=(12.5*(np.abs(np.diff(b['H'],axis=1,prepend=0))*(.0008+.02*np.nan_to_num(b['v'],nan=.04)))[:,4*s0:].sum()).round(1))
print('present',parts(),'no 200-day',parts(ma=False),'no brake',parts(brake=False))
now=full()
