"""money and forecast scores against the twin, by half-year"""
from core import *
@njit(cache=True)
def ydd(x,per):
    """mean over years of the worst fall inside the year of cumulated x"""
    s=0.; c=0; i=0; n=len(x)
    while i<n:
        j=i; e=k=0.; d=0.
        while j<n and per[j]//2==per[i]//2: e+=x[j]; k=max(k,e); d=max(d,k-e); j+=1
        if j-i>100: s+=d; c+=1
        i=j
    return s/max(c,1)
def prep(M):
    """everything that does not depend on the swing forecast"""
    r,v,FB,ma,FG=signals(M['p'],M['ppy']); tg=target(v,M['ppy']); n=len(r); M=dict(M); M.update(r=r,v=v,F=dict(B=FB,G=FG),ma=dict(B=ma,G=np.full(n,np.nan)),tg=tg,per=half(M['ix'])); vv=np.nan_to_num(v,nan=.02); u=np.clip(M['ex'],-8*vv,8*vv); u[M['still']]=0.
    z=np.nan_to_num(tg,nan=9.); M['u']=u/z; M['cs']=M['cost']/z; M['s0']=int(M['ppy'])+20; return M
def size(M,v): return np.minimum(M['tg']/np.fmax(v*M['ppy']**.5,1e-4),1.)
def hold(M,form,w0,line=.2): w0=np.where(M['still'],np.nan,w0); return books(M['p'],M['F'][form],w0,M['ma'][form],line)
def pl(M,H,c=1.): return H*M['u']-c*np.abs(np.diff(H,prepend=0))*M['cs']
def half_sum(M,x): s=M['s0']; return np.bincount(M['per'][s:-1],x[s:-1],minlength=NH)
def years(M): s=M['s0']; return np.bincount(M['per'][s:-1],minlength=NH)/M['ppy']
def compare(M,H,H0,late=False):
    """half-year gains at equal swing, points at 10% swing: gross, net, double cost; late = both a day later"""
    s=M['s0']; f=10/M['ppy']**.5; O={}
    if late: H=np.r_[0,H[:-1]]; H0=np.r_[0,H0[:-1]]
    for k,c in(('g',0.),('n',1.),('d',2.)):
        a,b=pl(M,H,c),pl(M,H0,c); sa,sb=a[s:-1].std(),b[s:-1].std()
        if sa<=0 or sb<=0: return None
        O[k]=half_sum(M,a/sa-b/sb)*f
        if k=='n': O['fall']=(ydd(a[s:-1]/sa,M['per'][s:-1]),ydd(b[s:-1]/sb,M['per'][s:-1]))
    return O
def pool(R,key,kinds,wt=None,hs=slice(None)):
    """R: list of (kind,years,dict). Mean over market-years in each kind, kinds weighted; half-year influence errors"""
    tot=0;inf=np.zeros(NH);W_=0;by={}
    for kd in kinds:
        Q=[(r[2][key][hs],r[1][hs]) for r in R if r[0]==kd and r[2] is not None]
        if not Q: continue
        D=np.sum([q[0] for q in Q],0);Y=np.sum([q[1] for q in Q],0)
        if Y.sum()<=0: continue
        g=D.sum()/Y.sum();e=(D-g*Y)/Y.sum();m=(Y>0).sum();se=((e**2).sum()*m/max(m-1,1))**.5;by[kd]=(g,se,len(Q));w=1. if wt is None else wt.get(kd,0.) if isinstance(wt,dict) else 1/se**2;tot+=w*g;z=np.zeros(NH);z[hs]=e;inf+=w*z;W_+=w
    m=(inf!=0).sum();return tot/W_,((inf/W_)**2).sum()**.5*(m/max(m-1,1))**.5,by
