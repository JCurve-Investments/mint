"""Part 4: how large must a true link with the next five days be to pay in MINT's Bitcoin half? Planted clues (a calculation, not evidence)."""
import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from p1 import *
d=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True);h=d.held;c=d.close;r=c.pct_change().fillna(0);tb=d.tb
r1=r.shift(-1).fillna(0) # row t = held at the close of t, earns the next day (link with e1 1.00)
H=h;TL=.5
def pay(pos,cost): return pos*(r1-tb)-cost*pos.diff().abs().fillna(0)
base=pay(H,0.0005); print('check',round((H*r1).corr(d.e1),3)); y5=fwd(p).shift(1).reindex(d.index) # base file's label t = start of day t = CoinMetrics' end of t-1
def use(S,kind,cost):
    S=S.reindex(d.index).fillna(0)          # S known at close t (already a day old)
    if kind=='size': q=(H*(1+TL*S).clip(0,2)).clip(0,1)
    else:
        inn=(H>0).astype(int);q=H.copy();st=0;a=S.fillna(0).values;hv=H.values;o=np.zeros(len(hv));m=1.
        for i in range(len(hv)):
            if hv[i]<=0: o[i]=0;continue
            if kind=='entry':
                if i==0 or hv[i-1]<=0: m=1+.5*a[i] ; m=min(max(m,0),2)
                o[i]=min(hv[i]*m,1)
            else: # exits: leave while the clue is in its lowest sixth
                o[i]=0 if a[i]<-1 else hv[i]
        q=pd.Series(o,H.index)
    g=pay(q,cost);k=base.std()/g.std();return ((g*k).mean()-base.mean())*36500
g=np.random.default_rng(3);z=y5.fillna(0);rz=(z.rank()/(len(z)+1)); from scipy.stats import norm
u=pd.Series(norm.ppf(rz),z.index)
def plant(rho,seed): # slow noise like the real clue (persistence .97), plus the truth
    e=np.random.default_rng(seed).normal(size=len(u)+400);n=np.zeros(len(e))
    for i in range(1,len(e)): n[i]=.9*n[i-1]+e[i]
    n=n[400:];n=(n-n.mean())/n.std();return pd.Series(rho*u.values+np.sqrt(1-rho**2)*n,u.index)
if __name__=='__main__':
    print('position above 0',round((H>0).mean(),2),' mean when in',round(H[H>0].mean(),2))
    for cost in(.0005,.001):
        for kind in('size','entry','exit'):
            print(cost,kind,{rho:f'{np.mean(w):+.1f} ({np.std(w):.1f})' for rho in(0,.03,.06,.1,.15) for w in [[use(plant(rho,s_),kind,cost) for s_ in range(40)]]},flush=True)
    for kind in('size','entry','exit'): print('the real clue',kind,round(use(x.shift(1),kind,.0005),1))
    print('gentler tilts, 5 bp')
    for TL in(.1,.2,.3): print(TL,{rho:f'{np.mean(w):+.2f} ({np.std(w):.2f})' for rho in(0,.03,.06,.1) for w in [[use(plant(rho,s_),'size',.0005) for s_ in range(40)]]},flush=True)
