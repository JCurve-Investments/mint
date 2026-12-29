"""Instrumented E1 ledger: order log, hourly places, daily sources, switches for execution and capital. Everything off = the project's ledger (test at the bottom)."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/fusion')
from rules4 import *; import run,copy,inspect
SRC='coins short funding tbill owed gold crash cfee cslip cimpact cswap cgold cfundfee cgoldfee gfin'.split(); HRC='T D K cx ck q G E cover mult'.split()
ZD=dict(band=-1.,edge=0.,ns=1.,dl=0.,A=0.,Y=1.,zs=.05,GF=0.,gs=0.,imp0=0.); ZK=list(ZD)
def _b():
    t=inspect.getsource(eng._v2.py_func).replace('@njit(cache=True)\n','').replace('def _v2(','def LX(').replace('glow,a):','glow,a,aSd,crd,z,sk,adv,gadv):')
    def R(a,b,c=1):
        nonlocal t; assert t.count(a)==c,(a,t.count(a)); t=t.replace(a,b)
    R('aS if live','aSd[d] if live',2); R('min(crash*E,','min(crd[d]*E,')
    R('n=len(pg);','band,edge,ns,dl,AC,YI,zs,GF,gs,_u=z; n=len(pg); PS=np.zeros((n+1,15)); HR=np.zeros((24*n,10)); LO=np.zeros((60000,9)); nlg=0; dd=0; nl=0; gl=0.; pend=False;')
    R("        if h==0 and d>0:\n            K+=K*kd[d-1];","        if h==0 and d>1: PS[dd,5]+=g*(pg[d-1]-pg[d-2])\n        if h==0 and d>0:\n            PS[dd,6]+=K*kd[d-1]; K+=K*kd[d-1];")
    R('c=abs(t-G)*gc*mult; T-=t-G+c; cost+=c;','c=abs(t-G)*gc*mult; c+=YI*.01*(abs(t-G)/E*AC/gadv[d])**.5*abs(t-G); T-=t-G+c; cost+=c; PS[dd,11]-=c; LO[nlg]=np.array([float(i),3.,(t-G)/E,0.,0.,pg[d-1],E,c/E,0.]); nlg+=1;')
    R('c=abs(tc)*both*mult; cost+=c; T-=c','c=abs(tc)*both*mult; cost+=c; T-=c; PS[dd,10]-=c')
    R('T+=z-z*fck*mult; cost+=c;','T+=z-z*fck*mult; cost+=c; PS[dd,10]-=c;')
    R('cost+=(y*fcx+z*fck)*mult;','cost+=(y*fcx+z*fck)*mult; PS[dd,10]-=(y*fcx+z*fck)*mult;')
    R('max(T+K,0.)','max(T+GF*G+K,0.)',3)
    R('if live and (h%6==0 or i==fix) and came:\n                j=i//6;','run_=i>=dl and (i-dl)%6==0\n            if live and (run_ or i==fix or nl>0 or tc!=0.) and came:\n                j=int(max(i-dl,0))//6;')
    R('new=wb[j]!=(wb[j-1] if j else 0.) or i==fix or bare;','new=pend or (run_ and wb[j]!=(wb[j-1] if j else 0.)) or i==fix or bare; daily=run_ and (i-dl)%24==0;')
    R("""                if new or tc!=0. or (h==0 and abs(gap)>zn*E):
                    if not new and abs(gap)<=zn*E: X=S-tc+q*P
""","""                cur=S-tc+q*P; go=new or (daily and abs(gap)>zn*E)
                if band>=0 and not bare and i!=fix:
                    go=False
                    if run_:
                        y=X-cur
                        if wb[j]==0.: go=cur>.001*E
                        elif abs(y)>band*E: go=True; X=X-(band*E*edge if y>0 else -band*E*edge)
                if sk[i] and not bare and i!=fix:
                    pend=pend or go; go=False
                elif go: pend=False
                if ns>1 and not bare and i!=fix:
                    if go and run_: nl=int(ns); gl=X/E
                    if nl>0: X=cur+(gl*E-cur)/nl; nl-=1; go=True
                if go or tc!=0.:
                    if not go: X=cur
""")
    R('D-=c; cost+=c; q+=t/P;','y=YI*sv_(vb[j])*(net/E*AC/adv[d])**.5*net; c+=y; PS[dd,7]-=abs(t)*cf*mult; PS[dd,8]-=net*(slip+sv*vb[j])*mult; PS[dd,9]-=y; LO[nlg]=np.array([float(i),0.,(t+tc)/E,t/E,tc/E,P,E,abs(t)*cf*mult/E,net*(slip+sv*vb[j])*mult/E]); nlg+=1; D-=c; cost+=c; q+=t/P;'.replace('sv_(vb[j])','vb[j]'))
    R('abs(D-Dt*E)>zd*E','(D-Dt*E>zs*k*E or D-Dt*E<-zd*E)',2)
    R('ck-=t/P; T-=c; cost+=c;','ck-=t/P; T-=c; cost+=c; PS[dd,10]-=c;')
    R('T+K+min(D,0.)-buy-.01*E','T+GF*G+K+min(D,0.)-buy*(1-GF)-.01*E'); R('(t<K and T<0)','(t<K and T+GF*G<0)')
    R('            dlow=1.; E0=E\n','            dlow=1.; E0=E; dd=d\n')
    R('        if q!=0.:\n            closed=False\n','        x=min((hair*cx*H[i]+D+q*(H[i]-P))/(-q*H[i]),9.) if q<0 else 9.; y=-q*(1+mm)-hair*cx; x_=min((D-q*P)/y/P,99.) if q<0 and y>0 else 99.; HR[i]=np.array([T/E,D/E,K/E,cx*P/E,ck*P/E,q*P/E,G/E,E,x,x_])\n        if q!=0.:\n            closed=False\n')
    R('D-=q*P*fund[d]/8760;','PS[dd,2]-=q*P*fund[d]/8760; PS[dd,0]+=(cx+ck)*(p[i+1]-P); PS[dd,1]+=q*(p[i+1]-P); D-=q*P*fund[d]/8760;')
    R('T+=T*r/24 if T>0 else T*(r+bor/365)/24','y=T+GF*G; y=y*r/24 if y>0 else y*(r+bor/365)/24; PS[dd,3]+=y; T+=y; y=(GF>0)*G*(r*365+.0025+gs)/8760; PS[dd,14]-=y; T-=y')
    R('D+=D*(r/24+bor/8760)','PS[dd,4]+=D*(r/24+bor/8760); D+=D*(r/24+bor/8760)')
    R('T-=(ck*P*ffee+G*gfee)*mult/8760','PS[dd,12]-=ck*P*ffee*mult/8760; PS[dd,13]-=G*gfee*mult/8760; T-=(ck*P*ffee+G*gfee)*mult/8760')
    R('return R','return R,PS,HR,LO[:nlg]'); d=dict(np=np); exec(t,d); return njit(d['LX'])
LX=_b(); E1=dict(CANDS['H2']); FORMS={'E1':E1,'X1':CANDS['X1'],'X0':CANDS['X0']}; XR=dict(mult=1.,late=0,bad=None,ev={},hurt=None)
def targets(M,x,form,cache): return inp(M,x,cache,False,None,**FORMS[form])
def ex(M,I,coins=.375,crash=.10,mult=1.,sk=None,adv=None,gadv=None,wb=None,P=None,ev=None,**z):
    """-> daily returns, R frame (array), daily sources, hourly places, order log"""
    assert set(z)<=set(ZD),z; Z=ZD|z; a=eng.P0|dict(S=coins,crash=max(crash,1e-9),mult=mult,refill=1.)|(P or {})|(ev or {}); n=len(I.pg); o=np.ones(n+1); w=I.wb if wb is None else wb
    L,PS,HR,LO=LX(M.p,M.H,M.L,w,I.vb,I.wg,I.pg,I.ses,M.ir,M.fund,M.kd,M.km,M.sh,M.glow,tuple(float(a[k]) for k in eng.KEYS),o*coins,o*max(crash,1e-9),tuple(float(Z[k]) for k in ZK),np.zeros(24*n,bool) if sk is None else sk,np.full(n+1,1e12) if adv is None else adv,np.full(n+1,1e12) if gadv is None else gadv)
    return L[1:,0]/L[:-1,0]-1,L,PS[:n]/L[:-1,:1],HR,LO
def real(): calendar(RD); run.DT=len(RD); return copy.copy(REAL)
WINS=('2015-10-01','2020-01-01')
def won(a): return np.asarray((RD>=pd.Timestamp(a))&(RD<=pd.Timestamp('2025-06-26')))
def fallmatch(y,c,f):
    a,b=.02,3.
    for _ in range(40): k=(a+b)/2; a,b=(k,b) if fall(scaled(y,c,k))<f else (a,k)
    return cagr(scaled(y,c,k))
def judge(x,y,ir,name,start,S=None,S0_=None):
    """x against y; S sources: cost lines saved a year"""
    on=won(start); a,b,c=x[on],y[on],ir[on]; u=(a-c).std()/(b-c).std(); z=scaled(b,c,u); ix=eng.cb(on.sum(),2000,seed=5); d=cagr(a[ix])-cagr(z[ix]); o=dict(name=name,start=start[:4],ret=cagr(a),fall=float(fall(a)),raw=cagr(a)-cagr(b),swing=u,eq=cagr(a)-cagr(z),err=d.std(),eqfall=cagr(a)-fallmatch(b,c,fall(a)))
    if S is not None: k=slice(7,14); s=36500*(S[on][:,k].sum(1).mean()-S0_[on][:,k].sum(1).mean()); o|=dict(cost=-36500*S[on][:,k].sum(1).mean(),saved=s,timing=o['eq']-s)
    return o
def conf(wb,m,sells=True):
    """target moves only if the last m decisions all lie on one side of the held target; then to the nearest of them"""
    o=wb.copy(); h=0.
    for j in range(len(wb)):
        x=wb[max(0,j-m+1):j+1]; lo,hi=x.min(),x.max()
        if lo>h: h=lo
        elif hi<h: h=hi if sells else wb[j]
        if not sells and wb[j]<h: h=wb[j]
        o[j]=h
    return o
if __name__=='__main__':
    M=real(); c={}
    for f in FORMS:
        r0,_,_=account(M,XR,FORMS[f],c); I=targets(M,XR,f,c); r,L,S,H,O=ex(M,I); print(f,'largest difference',np.abs(r-r0).max(),'sources less return',np.abs(S.sum(1)-r)[1:].max(),[(round(float(cagr(r[won(a)])),2),round(float(fall(r[won(a)])),2)) for a in WINS],'orders',len(O))
