"""HISTORY: ledger with lines, layers of each book, trades and episodes. Real data to 30 June 2025 only."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/round4/final/code')
import inspect,re
from cand import *
import eng
HO='/home/user/mint/research/academy/history/out/'; T0=DAYS.get_loc(T(LG)); YR=(ND-T0)/365.25
LINES=['btc','gold','funding','interest','fees','crash','cost']
def _src():
    s=inspect.getsource(eng._v2.py_func); s=s[s.index('def _v2'):]
    def sub(a,b,k=1):
        nonlocal s
        assert s.count(a)==k,(a,s.count(a)); s=s.replace(a,b)
    sub('def _v2(','def _v2x('); sub('R=np.zeros((n+1,18));','R=np.zeros((n+1,18)); A=np.zeros((n+1,7)); a0=a1=a2=a3=a4=a5=0.;')
    sub("K+=K*kd[d-1]; E=","a5+=K*kd[d-1]; K+=K*kd[d-1]; a1+=g*(pg[d-1]-pg[d-2]) if d>1 else 0.; E=")
    sub("D+=q*(p[i+1]-P)","D+=q*(p[i+1]-P)"); sub("D-=q*P*fund[d]/8760;","a0+=(cx+ck+q)*(p[i+1]-P); a2-=q*P*fund[d]/8760; D-=q*P*fund[d]/8760;")
    sub("T+=T*r/24 if T>0 else T*(r+bor/365)/24","z=T*r/24 if T>0 else T*(r+bor/365)/24; a3+=z; T+=z")
    sub("if D<0: D+=D*(r/24+bor/8760)","if D<0: z=D*(r/24+bor/8760); a3+=z; D+=z")
    sub("T-=(ck*P*ffee+G*gfee)*mult/8760","z=(ck*P*ffee+G*gfee)*mult/8760; a4-=z; T-=z")
    sub("dlow=1.; E0=E\n            if i==24*n: break","A[d,0]=a0; A[d,1]=a1; A[d,2]=a2; A[d,3]=a3; A[d,4]=a4; A[d,5]=a5; A[d,6]=-cost; dlow=1.; E0=E\n            if i==24*n: break"); sub('return R','return R,A'); return s
_n={'np':np,'njit':njit}; exec(_src(),_n); _v2x=njit(_n['_v2x'])
def ledger(M,I,**kw):
    """E at each midnight and the dollars each line brought on each day"""
    a=P0|kw; R,A=_v2x(M.p,M.H,M.L,I.wb,I.vb,I.wg,I.pg,I.ses,M.ir,M.fund,M.kd,M.km,M.sh,M.glow,tuple(float(a[x]) for x in KEYS)); E=R[:,0]; L=np.diff(A,axis=0); err=np.abs(L.sum(1)-np.diff(E)).max(); assert err<1e-9*E.max(),err
    assert np.allclose(E,v2(M,I,**kw).E.values); return NS(E=E,L=pd.DataFrame(L,DAYS,LINES),R=pd.DataFrame(R,columns=COL),err=err)
BL=['signal full size','size by swing','200-day rule','brake','cap .85','band']
def btc_layers(M,ma,ev,brake=.15):
    """stages[k][h]: holdings of book h on every 6-hour step after layer k; state arrays too"""
    p=M.p[::6][:-1]; n=len(p); S=np.zeros((6,4,n)); st=dict(on=np.zeros((4,n)),lo=np.zeros((4,n)),br=np.zeros((4,n)),v=np.zeros((4,n)))
    for h in range(4):
        q=p[h::4]; v=evol(q); s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; m=pd.Series(q).rolling(200).mean().values; lo=np.where(m==m,q<m,False); H,B=book(q,s,v,lo,.4,365.,ma,ev,brake,False)
        z=np.nan_to_num(np.minimum(.4/(v*365**.5),1)); a1=s*z; a2=a1*np.where(lo&ma,.5,1); a3=a2*np.where(B>0,.5,1); a4=np.minimum(a3,.85); up=lambda x:np.repeat(np.r_[0.,x],4)[4-h:][:n]
        for k,x in enumerate((s,a1,a2,a3,a4,H)): S[k,h]=up(x)
        for k,x in dict(on=s,lo=lo,br=B,v=np.nan_to_num(v,nan=.04)).items(): st[k][h]=up(x)
    return S,NS(**st),p
def gold_layers(M,ev,brake=.15):
    """daily holdings during calendar day d (move from d-1 to d), after each layer"""
    g=M.g; c=g.reindex(pd.date_range(g.index[0],DAYS[-1])).ffill(); s=(c.rolling(50).mean()>c.rolling(200).mean()).reindex(g.index).astype(float).values; gap=(c.rolling(50).mean()/c.rolling(200).mean()-1).reindex(DAYS); v=evol(g.values); a=g.index>=D0; H,B=book(g.values[a],s[a],v[a],np.zeros(a.sum(),bool),.12,252.,False,ev,brake,True)
    z=np.nan_to_num(np.minimum(.12/(v*252**.5),1))[a]; s=s[a]; f=lambda x:np.r_[0.,x[:-1]]     # decided one session earlier
    a1=s*z; a3=a1*np.where(B>0,.5,1); a4=np.minimum(a3,.85); D=lambda x:np.r_[0.,pd.Series(x,g.index[a]).reindex(DAYS).ffill().fillna(0).values[:-1]]; return np.array([D(f(s)),D(f(a1)),D(f(a3)),D(f(a4)),D(H)]),D(f(B)),gap.values,pd.Series(v,g.index).reindex(DAYS,method='ffill').values
GLN=['signal full size','size by swing','brake','cap .85','band']
def spells(on):
    d=np.diff(np.r_[0,on.astype(int),0]); return list(zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)))
def legs(p,up,down):
    L=[]; lo=hi=0; rising=False
    for i in range(1,len(p)):
        if not rising:
            if p[i]<p[lo]: lo=i
            elif p[i]>=p[lo]*(1+up): rising=True; hi=i
        else:
            if p[i]>p[hi]: hi=i
            elif p[i]<=p[hi]*(1-down): L.append((lo,hi)); rising=False; lo=i
    if rising: L.append((lo,hi))
    return L
