"""Shared: load path events, costs, exit rules, sizing, daily account series, statistics."""
from base import *
import glob
from cause1 import cl
IX=pd.date_range('2018-01-01','2025-06-30')
def L(k,dep=.08):
    r=pd.read_parquet(R3+f'ev2/{k}_{dep:.2f}.parquet');r['d']=r.ts//86400000;r['w']=.10/np.maximum(100,r.nset if k!='d' else 100);r['j0']=(r.x-r.t).clip(upper=241);return r
def cost(r,k): return (np.where(r.g>0,.0025,.001)+.0025) if k in 'bc' else (np.where(r.g>0,.002,.0002)+.002)
def paths(r): return [np.stack(r[c].values).astype('f8') for c in('cp','op','bp','brp')]
def exit_rule(cp,op,brp,ref,frac=.5,H=240,mode='half',bout=.10,h0=0):
    """minute of the decision -> out at next open. half: regained frac of the fall; time: H only; calm: breadth back under bout and at least h0 minutes held; both: half and calm"""
    n=len(cp);J=np.full(n,H+1);G=np.full(n,np.nan)
    if mode in('half','both'): hit=cp[:,1:H+1]>=frac*ref[:,None]
    if mode in('calm','both'): z=np.nan_to_num(brp[:,1:H+1],nan=0)<bout; 
    if mode=='calm': hit=z
    if mode=='both': hit=hit&z
    if mode=='time': hit=np.zeros((n,H),bool)
    if h0: hit[:,:h0]=False
    a=hit.argmax(1);J=np.where(hit.any(1),a+2,H+1);J=np.minimum(J,241);return J,op[np.arange(n),J]
def ser(ts,x): return pd.Series(np.asarray(x,float),index=pd.to_datetime(np.asarray(ts),unit='ms').floor('D')).groupby(level=0).sum().reindex(IX,fill_value=0.)
def st(s,a='2018-01-01',b='2025-06-30'):
    s=s[a:b];y=len(s)/365.25;m=s.groupby(s.index.to_period('M')).sum();t=min(s.mean()/s.std()*len(s)**.5,m.mean()/m.std()*len(m)**.5) if s.std()>0 else 0;pt=100*s.sum()/y;c=s.cumsum();return dict(pts=pt,se=abs(pt/t) if t else 0,t=t,worst=100*s.min(),no5=100*(s.sum()-s.nlargest(5).sum())/y,dd=100*(c.cummax()-c).max())
def show(n,q): print(f"{n:52s} {q['pts']:6.2f} ({q['se']:.2f}) t {q['t']:4.1f} worst {q['worst']:5.2f} no5 {q['no5']:5.2f} dd {q['dd']:.2f}",flush=True)
