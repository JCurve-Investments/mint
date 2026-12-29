"""Fusion funding study: instrumented hourly ledger, plain-coin ledger, fund form."""
import sys,inspect; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/preserve')
from rules2 import *
import rules2,run,copy
OUTF='/home/user/mint/research/fusion/funding/out/'; X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None)
def real(): calendar(RD); run.DT=len(RD)
NAMES='fund_recv fund_paid fund_long tbill dint coinfee goldfee c_contract c_goldtrade c_other m_D m_coin nD nCoin nK mult_close cover hourrise q0'.split(); NA=len(NAMES)
def _b():
    t=inspect.getsource(eng._v2.py_func).replace('@njit(cache=True)\n','').replace('def _v2(','def LX(').replace('glow,a):','glow,a,aSd,crd,PQ):')
    def R(a,b,c=1):
        nonlocal t; assert t.count(a)==c,(a,t.count(a)); t=t.replace(a,b)
    R('aS if live','aSd[d] if live',2); R('min(crash*E,','min(crd[d]*E,')
    R('n=len(pg);',f'n=len(pg); Q=np.zeros((n+1,{NA})); Q[:,15]=99.; Q[:,16]=99.;')
    R('q*=1-phi;','q*=1-PQ;')
    R('T-=t-G+c; cost+=c;','T-=t-G+c; cost+=c; Q[d,8]+=c/E;')
    R('D-=c; cost+=c; q+=t/P;','D-=c; cost+=c; Q[d,7]+=c/E; q+=t/P;')
    R('T+=t; D-=t; mv+=1','T+=t; D-=t; mv+=1; Q[d,10]+=abs(t)/E; Q[d,12]+=1')
    R('T-=c; cost+=c; mv+=1','T-=c; cost+=c; mv+=1; Q[d,11]+=abs(t)/E; Q[d,13]+=1')
    R('T+=K-t; K=t; mv+=1','T+=K-t; K=t; mv+=1; Q[d,14]+=1')
    R('            closed=False\n','            closed=False; z_=-q*(1+mm)-hair*cx; x_=(D-q*P)/z_/P if q<0 and z_>0 else 99.; Q[d,15]=min(Q[d,15],x_)\n            if q<0: Q[d,16]=min(Q[d,16],(hair*cx*H[i]+D+q*(H[i]-P))/(-q*H[i])); Q[d,17]=max(Q[d,17],H[i]/P-1)\n')
    R('D-=q*P*fund[d]/8760;','F_=-q*P*fund[d]/8760/E; Q[d,0]+=F_ if q<0 and F_>0 else 0.; Q[d,1]+=F_ if q<0 and F_<0 else 0.; Q[d,2]+=F_ if q>0 else 0.; D-=q*P*fund[d]/8760;')
    R('T+=T*r/24 if T>0 else T*(r+bor/365)/24','Q[d,3]+=(T*r/24 if T>0 else T*(r+bor/365)/24)/E; Q[d,4]+=(D*(r/24+bor/8760) if D<0 else 0.)/E; Q[d,5]-=ck*P*ffee*mult/8760/E; Q[d,6]-=G*gfee*mult/8760/E; Q[d,18]+=max(-q*P,0.)/E/24; T+=T*r/24 if T>0 else T*(r+bor/365)/24')
    R('return R','return R,Q'); d=dict(np=np); exec(t,d); return njit(d['LX'])
LX=_b()
def targets(M,A2=False):
    return _in3(M,X0,VER['6']|(dict(HD=1.,F1=1.) if A2 else {}),{})
from rules2 import _in3
def hedge(M,I,S=None,fund=None,PQ=0.,crash=.10,coins=.375,**kw):
    a=eng.P0|kw|dict(S=coins,refill=1.,crash=crash); n=len(I.pg); sd=np.full(n+1,a['S']) if S is None else np.r_[S,S[-1]]; cd=np.full(n+1,crash); a['S']=sd[0]
    L,Q=LX(M.p,M.H,M.L,I.wb,I.vb,I.wg,I.pg,I.ses,M.ir,M.fund if fund is None else fund,M.kd,M.km,M.sh,M.glow,tuple(float(a[x]) for x in eng.KEYS),sd,cd,float(PQ)); return L[1:,0]/L[:-1,0]-1,pd.DataFrame(L,columns=eng.COL),pd.DataFrame(Q[:-1],columns=NAMES)
@njit(cache=True)
def _plain(p,wb,vb,wg,pg,ses,ir,kd,zn,zg,fee,slip,sv,gc,gfee,crash,mult):
    """coins bought and sold every 6 hours as the hedge form's target; dollars in T-bills until used"""
    n=len(pg); E_=np.ones(n+1); Q=np.zeros((n,8)); T=1.; B=K=g=0.
    for d in range(n):
        if d>0:
            K+=K*kd[d-1]; G=g*pg[d-1]; E=T+K+B+G
            if ses[d-1]:
                t=.5*wg[d-1]*E
                if wg[d-1]!=(wg[d-2] if d>1 else 0.) or abs(G-t)>zg*E: c=abs(t-G)*gc*mult; T-=t-G+c; Q[d,1]+=c/E; g=t/pg[d-1]
        G=g*pg[d-1] if d>0 else 0.
        for h in range(4):
            j=4*d+h; E=T+K+B+G; X=.5*wb[j]*E; gap=B-X
            if wb[j]!=(wb[j-1] if j else 0.) or (h==0 and abs(gap)>zn*E): c=abs(gap)*(fee+slip+sv*vb[j])*mult; T+=gap-c; B=X; Q[d,0]+=c/E; Q[d,2]+=abs(gap)/E; Q[d,3]+=1
            if h==0:
                buy=max(.5*wg[d]*E-G,0.) if ses[d] else 0.; t=max(min(crash*E,T+K-buy-.01*E),0.)
                if t<K-.01*E or t>K+.01*E or (t<K and T<0): T+=K-t; K=t
                Q[d,5]=B/E; Q[d,6]=G/E; Q[d,7]=K/E
            x=T*ir[d]/4 if T>0 else T*(ir[d]+.05/365)/4; T+=x-G*gfee*mult/1460; Q[d,4]+=x/E; B*=p[j+1]/p[j]
        E_[d+1]=T+K+B+g*pg[d]*(1+0*kd[d])
    return E_,Q
def plain(M,I,mult=1.,fee=.001,crash=.1):
    E,Q=_plain(M.p[::6],I.wb,I.vb,I.wg,I.pg,I.ses,M.ir,M.kd,.02,.02,fee,.0003,.02,.0005,.001,crash,mult); return E[1:]/E[:-1]-1,pd.DataFrame(Q,columns='c_coin c_gold turn n tbill B G K'.split())
def funds(M,I,A2=False,crash=.1,x=X0):
    y,W,G=core3(M,I,x,dict(res=0.)|(dict(HD=1.,F1=1.) if A2 else {}),x['mult'],np.full(len(M.kd),.1)); r=(y-.3*M.ir-.1*M.kd)/.6; k=np.clip(1-W-G,0,crash); return r+k*(M.kd-M.ir),W,G
def two(a,b,cost=.0015,band=.02,every=30):
    """two sleeves, evened every 30 days when they are off by more than 1 point each; cost on what moves"""
    x=y=.5; o=np.zeros(len(a)); c_=0.; m=0
    for i in range(len(a)):
        e=x+y; x*=1+a[i]; y*=1+b[i]
        if i%every==every-1 and abs(x-y)>band*(x+y): t=abs(x-y)/2; k=2*t*cost; c_+=k/(x+y); m+=1; x=y=(x+y-k)/2
        o[i]=(x+y)/e-1
    return o,c_/len(a)*36500,m/len(a)*365
def win(s): return np.asarray((RD>=pd.Timestamp(s))&(RD<=pd.Timestamp('2025-06-26')))
STARTS={'2015-10':'2015-10-01','2020-01':'2020-01-01'}
def paths(M):
    n=len(RD); c=M.p[::24][:-1]; up=np.r_[np.zeros(30,bool),c[30:]>c[:-30]]; r=np.r_[0,c[1:]/c[:-1]-1]; sq=np.full(n,.03)
    for d in np.flatnonzero(r<=-.12): sq[d:d+14]=-.30                      # r[d] is known at the start of day d
    w=win('2020-01-01'); o={'0%':0.,'3%':.03,'-10%':-.10}; o={k:np.full(n,v) for k,v in o.items()}; o['actual']=REALF.copy(); o['fading']=np.linspace(.10,-.02,n); o['linked']=np.where(up,.12,-.04); o['squeezes']=sq; return o
real(); REALF=eng.world('real').fund; M=REAL
