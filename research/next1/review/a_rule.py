"""A: own ledger for rule R, from the words. Bitcoin in units; one or many books; coins; random hours"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute/exec_capital']
import os,numpy as np,pandas as pd
from lib import real,targets,XR,RD,inp,E1 as EO
from numba import njit
import spec
@njit
def run(p,w,v,ir,wg,pg,ses,acc,mn,lot,mode,near,fee,ro,gold):
    """acc dollars at the start, share stays fixed (mn, lot in dollars of acc). mode 0 R, 1 rest stays due after an order (first form), 2 too small = lost. ro 1: exit may be any size. gold 0/1"""
    nd=len(ir); E=1.; b=g=0.; o=np.zeros(nd); no=np.zeros(nd); stuck=np.zeros(nd*4); due=False; prev=0.; m=mn/acc; L=lot/acc
    for d in range(nd):
        e0=E
        for h in range(4):
            i=4*d+h; want=.5*w[i]*E; df=want-b
            if w[i]!=prev or (h==0 and abs(df)>.02*E): due=True
            prev=w[i]
            if due:
                a=abs(df)
                if L>0:
                    a=np.floor(a/(L*E)+(.5 if near else 1e-9))*L*E
                    if df<0 and (a>b or w[i]==0): a=np.floor(b/(L*E)+1e-9)*L*E
                if ro==1 and w[i]==0 and b>0: a=b
                if a>0 and (a>=m*E*(1-1e-9) or (ro==1 and w[i]==0)):
                    E-=a*(fee+.0003+.02*v[i]); b+=a if df>0 else -a; no[d]+=1
                    left=abs(want-b); due=mode==1 and left>1e-9*E
                elif mode==2: due=False
                elif L==0 and a==0: due=False
            stuck[i]=b/E if w[i]==0 else 0.
            r=p[i+1]/p[i]-1; c=E-b-g; E+=b*r+c*(ir[d] if c>0 else ir[d]+.05/365)/4; b*=1+r
        if gold and d:
            r=pg[d]/pg[d-1]-1; E+=g*r-g*.001/365; g*=1+r
            if ses[d]:
                y=.5*wg[d]*E-g
                if wg[d]!=wg[d-1] or abs(y)>.02*E: E-=abs(y)*.0005; g+=y
        o[d]=E/e0-1
    return o,no,stuck
def cagr(x): return 100*np.expm1(np.log1p(x).mean()*365)
def fall(x): e=np.r_[1,np.cumprod(1+x)]; return 100*(1-e/np.maximum.accumulate(e)).max()
def err(z): q=[z[k:k+91].mean() for k in range(0,len(z)-45,91)]; return np.std(q,ddof=1)/len(q)**.5*36500
M=real(); C={}; I=targets(M,XR,'E1',C); P=M.p[::6]; ND=len(M.ir); PB=107320.
W1=np.asarray((RD>='2015-10-01')&(RD<='2025-06-26')); W2=np.asarray((RD>='2020-01-01')&(RD<='2025-06-26'))
CASE=[('$10',10,0.),('$100',100,0.),('.001',.001*PB,.001*PB)]
def go(w=I.wb,acc=5e3,mn=0.,lot=0.,mode=0,near=1,fee=.0005,ro=0,p=P,v=I.vb,ir=M.ir,gold=1): return run(p,w,v,ir,I.wg if gold else np.zeros(len(ir)),I.pg if gold else np.ones(len(ir)),I.ses if gold else np.zeros(len(ir),bool),acc,mn,lot,mode,near,fee,ro,gold)
if __name__=='__main__':
    w0,_=spec.weights(dict(asset='btc',p=P.astype(float))); print('weights: filed form against spec.py, largest difference since Oct 2015',np.abs(w0['E1'][4*np.argmax(W1):]-I.wb[4*np.argmax(W1):len(w0['E1'])]).max())
    r0,n0,_=go(); print('ideal',[(round(cagr(r0[w]),2),round(fall(r0[w]),2),round(n0[w].mean()*365)) for w in(W1,W2)],'share of time E1 wants none',round((I.wb[4*np.argmax(W1):]==0).mean(),2),'moves to zero a year',round((np.diff((I.wb[4*np.argmax(W1):]==0).astype(int))==1).sum()/9.74,1))
    for acc in(5e3,1e4):
        for nm,m,l in CASE:
            for md,k in(('R',0),('rest stays due',1),('lost, one net order',2)):
                r,n,s=go(acc=acc,mn=m,lot=l,mode=k); s=s[4*np.argmax(W1):]; z=s[s>0]
                print(f'{acc:6.0f} {nm:5s} {md:20s}',[(f'{cagr(r[w])-cagr(r0[w]):+.2f} ({err(r[w]-r0[w]):.2f})',round(fall(r[w]),1),round(n[w].mean()*365)) for w in(W1,W2)],f'left at zero: {100*(s>0).mean():.1f}% of time, most {100*s.max():.2f}% of account')
        B=[inp(M,XR,{},False,None,**(EO|dict(hours=(h,),looks=(q,)))).wb for h in range(4) for q in(20,25,30,35,40)]
        for nm,m,l in CASE:
            for tx,md,ro in(('20 books, lost, exits too',2,0),('20 books, lost, exits always filled',2,1),('20 books, kept due',0,0)):
                z=[go(w=b,acc=acc/20,mn=m,lot=l,mode=md,ro=ro) for b in B]; r=np.mean([q[0] for q in z],0); y=np.mean([go(w=b)[0] for b in B],0)
                print(f'{acc:6.0f} {nm:5s} {tx:36s}',[(f'{cagr(r[w])-cagr(y[w]):+.2f} ({err(r[w]-y[w]):.2f})',round(fall(r[w]),1)) for w in(W1,W2)])
