"""Reviewer b, part 2b: own lab engine for size / filter / direction at strengths 0..0.15 on wild and blocks; found calibration."""
import sys,json,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/mint/research/p226');import bench as b
from scipy import stats as st
sys.path.insert(0,'/home/user/mint/research/p226/review/b');N0=260;n=150
def ewstd(r): return pd.DataFrame(r.T).ewm(halflife=20,min_periods=5).std().shift(1).bfill().values.T
def run(gen,fmt,rho,seed,hl=5,h=5,asset='btc',shift=0):
    rb,rg=b.worlds(gen,n,seed);N=rb.shape[1];phi=.5**(1/hl);g=np.random.default_rng(seed+9);x=np.empty((n,N));x[:,0]=g.standard_normal(n)
    for t in range(1,N): x[:,t]=phi*x[:,t-1]+(1-phi*phi)**.5*g.standard_normal(n)
    r=rb if asset=='btc' else rg;s=ewstd(r);r=r.copy();r[:,1:]+=rho*h**.5*(1-phi)/(1-phi**h)*x[:,:-1]*s[:,1:]
    if asset=='btc': rb=r
    else: rg=r
    hb,hg=b.rule(rb,rg);t=lambda q:np.abs(np.diff(q,axis=1,prepend=0));base=.5*(hb*rb-t(hb)*.001)+.5*(hg*rg-t(hg)*.0005);H,c=(hb,.001) if asset=='btc' else (hg,.0005)
    z=np.zeros_like(x);z[:,1+shift:]=x[:,:N-1-shift]
    if fmt=='direction':
        w=np.clip(np.clip(z,-2.5,2.5)*.1/365**.5/np.maximum(ewstd(r),1e-4),-1.5,1.5);w=pd.DataFrame(w.T).ewm(halflife=2).mean().values.T;p=w*r-t(w)*c;p=p[:,N0:];B=base[:,N0:];new=B+np.minimum(.2*B.std(1,keepdims=True)/p.std(1,keepdims=True),3)*p
    else:
        m={'size':np.clip(1+.5*np.clip(z,-2.5,2.5),0,2),'filter':np.where(z<-.84,0,1.)}[fmt];w=np.minimum(H*m,.85);new=(base+.5*(w-H)*r-.5*(t(w)-t(H))*c)[:,N0:];B=base[:,N0:]
    k=B.std(1)/new.std(1);G=36500*(new.mean(1)*k-B.mean(1));d=new*k[:,None]-B;q=d[:,:3640].reshape(n,40,91).mean(2);tt=q.mean(1)/q.std(1)*40**.5
    return G.mean(),G.std()/n**.5,(G>0).mean(),(tt>1.67).mean(),G.std()
for a in ('btc','gold'):
  for fmt in ('size','filter','direction'):
    for gen in ('wild','blocks'):
        o=[run(gen,fmt,r,4242,asset=a) for r in (0,.07,.15)];print(a,fmt,gen,[f'{v[0]:+.2f}({v[1]:.2f}) better {v[2]:.2f} found {v[3]:.2f} sd {v[4]:.1f}' for v in o],flush=True)
    L=b.lab_clue(fmt,asset=a,n=150)['results'];print('   bench exam',{k:(L[k]['gain'],L[k]['se'],L[k]['found']) for k in ('none','moderate','strong')},flush=True)
