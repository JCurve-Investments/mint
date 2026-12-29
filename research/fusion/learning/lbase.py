"""D2, its factor plug, the learner's rows. Paper only, nothing after June 2025."""
import sys,os,json,hashlib; sys.dont_write_bytecode=True; os.environ.setdefault('NUMBA_CACHE_DIR','/tmp/fu_learn')
R0='/home/user/mint/research/'; ME=R0+'fusion/learning/'
sys.path[:0]=[R0+'fusion',R0+'preserve']
from past4 import *
sys.path[:0]=[R0+'playground/learn',R0+'academy/learn',R0+'preserve/learn2']
import jl0,soft2,learner as LN,stream,core as KC
FZ=json.load(open(R0+'preserve/learn2/FROZEN2.json')); assert hashlib.sha256(open(R0+'preserve/learn2/soft2.py','rb').read()).hexdigest()==FZ['code']['soft2.py']
D2=CYC3['D2']; BK={k:v for k,v in D2.items() if k in('looks','NS')}
def learn(rows): return soft2.run(rows,365,**FZ['settings'])
def plug(M,c,fac=None,wb=None,**o):
    """D2's daily returns with its Bitcoin holding multiplied by fac (by day), or replaced by wb (quarter days)"""
    s=dict(D2)|o
    if fac is None and wb is None: return account(M,X,s,c)
    k=('B',)+tuple(sorted((a,str(b)) for a,b in BK.items())); w0,v=inp0(M,c); w=w0*np.repeat(fac,4) if wb is None else wb
    d={a:b for a,b in c.items() if a[0] in('G','P')}; d[k]=(w,v); return account(M,X,s,d)
def inp0(M,c):
    k=('B',)+tuple(sorted((a,str(b)) for a,b in BK.items()))
    if k not in c: inp(M,X,c,False,None,**BK)
    return c[k]
