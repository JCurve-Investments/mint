"""Month-by-month portfolio with contract continuity, bands, costs. Costs in fractions per unit traded."""
import numpy as np,pandas as pd,json,glob
from core import D,OUT,RUN,U,xrank,neutral,guard
from bt import sim
FN=None
from feats import FN
CO=pd.read_parquet(D+'cost.parquet').set_index(['m','sym'])
_c={}
def get(m,suf=''):
    guard(m)
    if (m,suf) not in _c:
        z=np.load(D+f'feat/{m}{suf}.npz');d={k:z[k] for k in z.files};d['half']=CO.loc[m].half_bp.reindex(d['syms']).to_numpy()/1e4;d['tick']=CO.loc[m].tick_bp.reindex(d['syms']).to_numpy();_c[(m,suf)]=d
    return _c[(m,suf)]
def months(a,b): return [m for m in sorted(U) if a<=m<=b]
def weights(d,score,mode='rank',cap=None,elig=None):
    """score K x N -> neutral weights, gross 1"""
    ok=d['ok'] if elig is None else d['ok']&elig(d);z=xrank(score,ok)
    if mode.startswith('top'):
        q=float(mode[3:])/100;z=np.where(z>=.5-q,1.,np.where(z<=-.5+q,-1.,np.where(np.isfinite(z),0.,np.nan)))
    if 'cub' in mode: z=z**3
    if 'iv' in mode: z=z/np.maximum(d['sig'],1e-4)
    w=neutral(z,d['beta'])
    if cap:
        for _ in range(3): w=np.clip(w,-cap,cap);w=neutral(np.where(np.isfinite(z),w,np.nan),d['beta'])
    return w
def run(ms,target,band=0.,fee=.0005,spread=1.,every=1,kappa=1.,suf='',keep=False,extra=None,phase=0):
    """target(m,d)->K x N weights. band in units of 1/N gross. Returns hourly frame: gross, cost, turnover, price part"""
    prev={};out=[];Ws=[]
    for m in ms:
        d=get(m,suf);W=np.asarray(target(m,d),float);K,N=W.shape;sy=list(d['syms']);c=np.repeat((fee+spread*d['half'])[None],K,0)
        if extra is not None: c=c+extra(m,d)
        w0=np.array([prev.pop(s,0.) for s in sy]);g0=float((w0*d['first']).sum());cl=sum(abs(x) for x in prev.values());c0=cl*(fee+spread*2e-4)
        if every>1:
            W=W.copy();h=((d['ts']//300+1)//12+phase)%every!=0;W[h]=np.nan
        b=np.full(N,band/N)
        g,cc,to,H,wl=sim(W,b,np.nan_to_num(d['ret']).astype(float),np.nan_to_num(d['retp']).astype(float),c,d['can'],w0,kappa)
        gp=(H*np.nan_to_num(d['retp'])).sum(1);g[0]+=g0;gp[0]+=g0;cc[0]+=c0;to[0]+=cl
        out.append(pd.DataFrame(dict(ts=pd.to_datetime(d['ts']+300,unit='s'),g=g,c=cc,to=to,gp=gp,gross=np.abs(H).sum(1),btc=d['btc'])));prev=dict(zip(sy,wl))
        if keep: Ws.append((m,H))
    o=pd.concat(out).set_index('ts');o['n']=o.g-o.c
    return (o,Ws) if keep else o
def stat(o,col='n'):
    x=o[col].groupby(o.index.floor('D')).sum();s=x.mean()/x.std()*365**.5;eq=x.cumsum();dd=(eq-eq.cummax()).min();w=x.to_numpy();w=w[:len(w)//5*5].reshape(-1,5).mean(1)
    return dict(ann=x.mean()*365*100,sh=s,dd=dd*100,t=w.mean()/w.std()*len(w)**.5)
def line(name,o):
    n=stat(o);g=stat(o,'g');y=[stat(q) for _,q in o.groupby(o.index.year)]
    return f"{name:34s} gross {g['ann']:6.1f}% Sh {g['sh']:5.2f} | price {o.gp.mean()*8760*100:6.1f} | turn/d {o.to.mean()*24:5.2f} | net {n['ann']:7.1f}% Sh {n['sh']:6.2f} dd {n['dd']:6.1f} t {n['t']:5.1f} | yrs "+' '.join(f"{a['ann']:.0f}({a['sh']:.1f})" for a in y)

def fwd(d,h,k,price=False):
    """buy-and-hold return from step k to k+h, funding included unless price"""
    p=np.vstack([np.ones(d['ret'].shape[1]),np.cumprod(1+np.nan_to_num(d['retp']).astype(float),0)]);y=p[k+h]/p[k]-1
    if price: return y
    f=np.vstack([np.zeros(d['ret'].shape[1]),np.cumsum(np.nan_to_num(d['retp']-d['ret']).astype(float),0)]);return y-(f[k+h]-f[k])
