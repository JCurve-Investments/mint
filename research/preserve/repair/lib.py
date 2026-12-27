"""Loads the research engine before and after engine.patch side by side (copies in a temporary folder; nothing in the repository is changed) and makes artificial paths."""
import os,sys,shutil,subprocess,tempfile,importlib.util,inspect; sys.dont_write_bytecode=True
import numpy as np
from numba import njit
from types import SimpleNamespace as NS
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../..'); FILES=('research/round4/final/code/eng.py','research/academy/base.py','research/academy/run.py','research/playground/rules.py')
TMP=tempfile.mkdtemp(prefix='pr_repair_'); import atexit; atexit.register(shutil.rmtree,TMP,True)
def _tree(name,reverse):
    d=f'{TMP}/{name}'
    for f in FILES: os.makedirs(os.path.dirname(f'{d}/{f}'),exist_ok=True); shutil.copy(f'{ROOT}/{f}',f'{d}/{f}')
    r=['-R'] if reverse else []; p=lambda *a: subprocess.run(['patch','-p1','-s','-f',*r,*a,'-i',HERE+'/engine.patch'],cwd=d,capture_output=True,text=True)
    if p('--dry-run').returncode==0: assert p().returncode==0; return d,True
    return d,False
def _load(name,d):
    f=f'{d}/{FILES[0]}'; s=importlib.util.spec_from_file_location('eng_'+name,f); e=importlib.util.module_from_spec(s); sys.modules['eng_'+name]=e; s.loader.exec_module(e)
    t=open(f'{d}/{FILES[1]}').read(); a=t.index('def _build():'); b=t.index('# ------------------------------------------------ New York ledger'); g=dict(np=np,eng=e,inspect=inspect,njit=njit); exec(t[a:b],g); return e,g['ledger']
_o,_a=_tree('old',True); _n,_b=_tree('new',False); assert _a!=_b,'engine.patch fits neither the old nor the repaired files'
ENG_OLD,LED_OLD=_load('old',_o); ENG_NEW,LED_NEW=_load('new',_n)
old=lambda M,I,*a,**k: LED_OLD(M,I,*a,**(k|dict(refill=False)))          # the engine as it was
academy=lambda M,I,*a,**k: LED_OLD(M,I,*a,**(k|dict(refill=True)))       # the academy's switch
new=lambda M,I,*a,**k: LED_NEW(M,I,*a,**(k|dict(refill=True)))           # engine.patch
sell=lambda M,I,*a,**k: LED_NEW(M,I,*a,**(k|dict(refill=2)))          # engine.patch with the option: unwanted coins at the exchange are sold while waiting
off=lambda M,I,*a,**k: LED_NEW(M,I,*a,**(k|dict(refill=False)))          # engine.patch, repair switched off
COL=ENG_OLD.COL; C={k:i for i,k in enumerate(COL)}
def path(p,wb=0.,wg=0.,hi=None,lo=None,vol=.04,ir=.03,fund=.03,kd=None):
    """Artificial market from hourly prices p (24n+1). wb, wg: sizes held throughout; gold stands still."""
    n=(len(p)-1)//24; H=np.maximum(p[1:],p[:-1]) if hi is None else hi; L=np.minimum(p[1:],p[:-1]) if lo is None else lo; z=np.zeros(n)
    f=lambda x,m: np.full(m,float(x)) if np.isscalar(x) else x
    return NS(p=p,H=H,L=L,ir=np.full(n,ir/365),fund=np.full(n,fund),kd=z if kd is None else kd,km=z,sh=z,glow=z),NS(wb=f(wb,4*n),vb=np.full(4*n,vol),wg=f(wg,n),pg=np.ones(n),ses=np.ones(n,bool))
def jump(J,days=30,at=5*24+3,back=None,hours=1,wb=0.,wg=0.,noise=0.,seed=1,**k):
    """Flat price 100, at hour `at` it rises by the factor J (over `hours`), and after `back`=(hours, factor of the start) moves again. noise: size of the hourly swing."""
    n=24*days; q=np.zeros(n+1); q[at+1:at+1+hours]+=np.log(J)/hours; p=100*np.exp(np.cumsum(q))
    if back: p[at+hours+back[0]:]=100*back[1]
    w=np.exp(noise*np.random.default_rng(seed).standard_normal(n+1)) if noise else 1.; p=p*w; return path(p,wb,wg,**k)
