"""Hourly decision table. Decision k uses bars finished at the full hour (row Tc-1+12k), trades at the close of the next bar, holds 12 bars."""
import sys,time
from core import *
KS=lambda S:np.arange(0,S.T//12)
FN=['REV1','REV3','REV6','REV12','REV24','REV48','REV96','REV288','FLOW3','FLOW12','FLOW48','FLOW96','FLOW288','PEER3','PEER12','PEER24','PEER96','PREM1','PREM12','PREM96','PREM288','PREM864','PREM2016','PREMdm12','FUND3','FUND21','LEAD6','LEAD48','TOD20','LOWVOL','AGAINST24','VOLR12']
def feats(m,plant=None,rng=None,step=12,off=0):
    S=load(m,plant,rng);Tc=S.Tc;t=Tc-1+step*np.arange(0,S.T//step)+off;t=t[t+1<Tc+S.T];f={}
    g=lambda c,L:np.where(t[:,None]>=L,c[t]-c[np.maximum(t-L,0)],np.nan)
    for L in(1,3,6,12,24,48,96,288): f[f'REV{L}']=-g(S.cr,L)
    q={L:g(S.cq,L) for L in(3,12,24,48,96,288)}
    for L in(3,12,48,96,288): f[f'FLOW{L}']=g(S.cs,L)/np.maximum(q[L],1)
    signals_P(S)
    for L in(3,12,24,96): z=-f[f'REV{L}']/S.sig;f[f'PEER{L}']=z@S.P.T-z
    pc=np.cumsum(np.nan_to_num(S.prem),0)
    for L in(1,12,96,288,864,2016): f[f'PREM{L}']=np.where(S.prem_ok[t],-g(pc,L)/L,np.nan)
    f['PREMdm12']=f['PREM12']-f['PREM864']
    fc=np.cumsum(S.fund,0);f['FUND3']=-g(fc,288);f['FUND21']=-g(fc,2016)
    for L in(6,48):
        x=S.cb[L:Tc]-S.cb[:Tc-L];x=x[::L][:-1];y=(S.cr[L:Tc]-S.cr[:Tc-L])[::L][1:];k=min(len(x),len(y));x=x[:k]-x[:k].mean();lb=(x@(y[:k]-y[:k].mean(0)))/(x@x)
        f[f'LEAD{L}']=(S.cb[t]-S.cb[t-L])[:,None]*lb/S.sig
    h=np.zeros_like(S.cr);h[:-13]=S.cr[13:]-S.cr[1:-12];f['TOD20']=sum(h[np.maximum(t-288*d,0)] for d in range(1,21))/S.sig
    v2=np.cumsum(np.clip(S.res,-.1,.1)**2,0);vd=np.sqrt(np.maximum(g(v2,288)/288,1e-10));f['LOWVOL']=-vd
    zr=xrank(-f['REV24'],S.ok[t]);zf=xrank(g(S.cs,24)/np.maximum(q[24],1),S.ok[t]);f['AGAINST24']=np.where(np.sign(zr)!=np.sign(zf),f['REV24']/S.sig,0)
    f['VOLR12']=q[12]/12/np.maximum(q[288]/288,1)
    X=np.stack([xrank(f[k],S.ok[t]) for k in FN],-1).astype('f4')
    CT=np.concatenate([np.cumsum(S.tot,0)]);e=np.minimum(t+1+step,Tc+S.T-1);ret=CT[e]-CT[t+1]
    CP=np.cumsum(S.r,0);retp=CP[e]-CP[t+1]
    can=S.live[t+1]&S.ok[t]
    np.savez(D+f'feat/{m}{"" if step==12 and off==0 else f"_{step}_{off}"}.npz',X=X,ret=ret.astype('f4'),retp=retp.astype('f4'),first=S.tot[Tc:t[0]+2].sum(0).astype('f4') if t[0]+2>Tc else np.zeros(S.n,'f4'),can=can,ok=S.ok[t],beta=S.beta,sig=S.sig,vd=vd.astype('f4'),adv=S.adv/pd.Period(str(pd.Period(m)-1)).days_in_month,rank=S.rank,syms=np.array(S.syms),ts=S.ts[t],btc=(np.cumsum(S.btc)[e]-np.cumsum(S.btc)[t+1]).astype('f4'),raw_prem=np.nan_to_num(-f['PREM96']).astype('f4'))
def signals_P(S):
    z=np.nan_to_num((S.reh-S.reh.mean(0))/(S.reh.std(0)+1e-9));cc=z.T@z/len(z);np.fill_diagonal(cc,-9);cc[:,~S.enough]=-9;S.P=np.zeros((S.n,S.n))
    if S.n>=12:
        k=min(10,S.n-1);S.P[np.arange(S.n)[:,None],np.argsort(-cc,1)[:,:k]]=1/k
if __name__=='__main__':
    for m in sorted(U):
        if sys.argv[1]<=m<=sys.argv[2]: t0=time.time();feats(m);print(m,round(time.time()-t0,1),flush=True)
