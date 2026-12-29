"""HIDDEN BANK 5, ten-year histories. Sealed. Needs a process of its own: the calendar (420 warm-up + 3,640 counted days, to 29 June 2025) is set when the laboratory is loaded.
from exam5long import WORLDS,make_long; M,x=make_long('L1',h); then rules2's one3(M,x,version,switches,cache). Do not import exam5, base, gen or rules2 before this module.
Same mechanisms as exam5 (h % 3). A strength by day multiplies only the predictable slow part of the price; the mean pace stays.
x['truth']: family, strength and gold_strength by engine day (length DT; the first S0 days are warm-up), change = list of counted days (0 = first counted day) at which the strength changed. For scoring only: no rule may read it."""
import os,sys; sys.dont_write_bytecode=True
if 'gen' in sys.modules: assert sys.modules['gen'].N3==3640,'exam5long needs its own process, or AC_N3=3640 set before anything else is loaded'
os.environ['AC_N3']='3640'
_h=os.path.dirname(os.path.abspath(__file__))
if _h not in sys.path: sys.path.insert(0,_h)
import exam5; from exam5 import *
assert N==3640 and DT==4060
FAM=dict(L1='trend premium stays',L2='premium halves at a random time',L3='premium dies suddenly',L4='premium fades slowly',L5='premium dies and returns',L6='ordinary, strength changes all the time'); WORLDS={w:dict(family=f) for w,f in FAM.items()}
def strength(w,g):
    """by counted day 0..N-1, plus the days of change"""
    k=np.ones(N); u=np.arange(N); a=int(g.integers(int(.10*N),int(.88*N)))
    if w=='L1': return k,[]
    if w=='L2': k[a:]=.5; return k,[a]
    if w=='L3': k[a:]=0.; return k,[a]
    if w=='L4': a=int(g.integers(int(.03*N),int(.60*N))); n=dur(g,540,2200); return np.interp(u,[a,a+n],[1.,g.uniform(0.,.25)]),[a,min(a+n,N)]
    if w=='L5': a=int(g.integers(int(.08*N),int(.70*N))); b=a+dur(g,300,1500); k[a:b]=0.; return k,[a]+([b] if b<N else [])
    return np.clip(1+.55*slow(g,N,(120,.7),(600,1.)),0.,2.2),[]
def body(o,g):
    """ordinary ten years: pace, a market that slowly gets calmer or not, and a few bad days, the same for every family"""
    f=np.exp(np.interp(np.arange(LT),[0,LT],[0.,-g.uniform(-.05,.55)])+.12); o.r*=f[:,None]; o.h*=f[:,None]; o.l*=f[:,None]
    pace(o,0,N,g.normal(.30,.09),.8)
    for d in dates(g,int(g.poisson(2.5)),10,N-20): sudden(o,d,fall(g),g.uniform(.1,.8)*(g.random()<.4),g.uniform(.01,.04)*(g.random()<.3)); trouble(o,d,dur(g,1,14),g.uniform(.2,.9)); alive(o,d)
def history_long(w,h,mech=None):
    g=np.random.default_rng([SEED+17,zlib.crc32(('ten years '+w).encode()),h]); k,ch=strength(w,g); both=w!='L1' and g.random()<.35; kg=k if both else np.ones(N); if_=np.r_[np.full(W0,k[0]),k]; ig=np.r_[np.full(W0,kg[0]),kg]
    o,x=exam5.history('ten '+w,h,mech,if_,ig,body); x['truth']=dict(family=FAM[w],change=ch,strength=if_[PRE:],gold_strength=ig[PRE:]); return o,x
def make_long(w,h,mech=None): o,x=history_long(w,h,mech); return finish(o,x),x
make=make_long
