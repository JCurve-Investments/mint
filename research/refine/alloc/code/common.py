"""Shared: halves of MINT as separate returns above T-bills, statistics. Paper research; cut at 30 June 2025."""
import os,sys,json; os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True
sys.path[:0]=["/home/user/mint/research/refine/bench","/home/user/mint/research/refine/cost","/home/user/mint/research/refine/falls/code"]
from dd import *; import costlib as K
OUT='/home/user/mint/research/refine/alloc/out/'; ND=RAW+'/refine_alloc/'; T=pd.Timestamp; A20,Z20='2020-01-01','2025-06-30'
def halves(M,c=None):
    """b, g: daily return above T-bills of the Bitcoin and the gold half, each on its own money, all bench costs inside."""
    c=c or mint(M); p=account(M,c,parts=True,start=None); r=np.maximum(M.ir,0); sb=np.nan_to_num(btc_vol(M)[::4],nan=.04); sg=np.nan_to_num(gold_vol(M),nan=.01)
    R=.5*p.wb*p.rb+.5*p.rg*p.wg; kb=(p.wb*(p.rb-R)).abs()*(.0008+.02*sb); kg=(p.wg*(p.rg-R)).abs()*(.0032+.02*sg)*M.dec
    b=2*(p.btc+p.btc_cost+p.funding)-kb-r; g=2*(p.gold+p.gold_cost+p.gold_cash)-kg-r; return b,g,pd.Series(r,M.days),p
def mix(b,g,r,x,k=1.,fin=.005): return r+k*(x*b+(1-x)*g)-max(k-1,0)*fin/365
def sh(e): e=np.asarray(e); return e.mean(-1)/e.std(-1)*365**.5
def holm(p):
    p=np.asarray(p,float); o=np.argsort(p); q=np.empty(len(p)); m=0
    for i,j in enumerate(o): m=max(m,min(1,(len(p)-i)*p[j])); q[j]=m
    return q
def cboot(n,B=2000,L=91,seed=11): g=np.random.default_rng(seed); return ((g.integers(0,n,(B,n//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
def save(n,o): json.dump(clean(o),open(OUT+n+'.json','w'),indent=1)
