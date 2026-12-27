import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/round4/final/code']
from eng import *
RV='/home/user/mint/research/round4/explain12/review/out/'
@njit
def bk4(p,s,v,tgt,band,cap,brake,fr,c0,c1):
    """one daily book on closes: net daily return after funding and cost; w held i->i+1"""
    n=len(p); x=np.zeros(n); H=np.zeros(n); e=k=1.; h=0.
    for i in range(n-1):
        b=e<(1-brake)*k; w=0.
        if s[i]>0 and v[i]==v[i]: w=min(tgt/(v[i]*365**.5),1.)*(.5 if b else 1.); w=min(w,cap)
        c=0.
        if abs(w-h)>band or (w==0 and h>0): c=abs(w-h)*(c0+c1*v[i]); h=w
        r=p[i+1]/p[i]-1; x[i+1]=h*r-h*fr/365-c; e*=1+h*r; k=max(k,e); H[i]=h
    return x,H
def sig(p,L): s=np.zeros(len(p)); s[L:]=p[L:]>p[:-L]; return s
def rule(p,L=30,tgt=.4,band=.2,cap=.85,brake=.15,fr=.03,c0=.0008,c1=.02): return bk4(p,sig(p,L),evol(p),tgt,band,cap,brake,fr,c0,c1)
YR=365.; SH=lambda x:x.mean()/x.std()*YR**.5
def bix(n,B=2000,L=91,seed=5): return ((np.random.default_rng(seed).integers(0,n,(B,-(-n//L)))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
