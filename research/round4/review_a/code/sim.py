"""REVIEW-A planning simulator, 6-hour steps. One history = 40 blocks of 91 days (3,640 days). Sizes decided at a step's end act one step later."""
from eng import *
def pools(goldk='gld'):
    """per-step excess, risk, cost of one unit of size change, Bitcoin share, low; for the five portfolios"""
    s=pd.read_csv('/home/user/mint/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True); s=cut(s); O={}
    for nm,rule in(('MINT',1.),('M200',.5)):
        D=build(rule,goldk=goldk); x=account(D); T4=np.repeat(D['T'],4)/4; e=x-T4; k=np.repeat(D['days']>='2015-10-01',4)
        bs=.5*D['wb']; gs=.5*np.repeat(D['pw'],4); sb=D['sb']; sg=np.repeat(D['sg'],4)*(252/365)**.5; risk=np.sqrt((bs*sb)**2+(gs*sg)**2)*365**.5
        cost=bs*(.0008+.02*sb)+gs*(.0032+.02*sg)+.375*.0021; low=bs*D['lowb']; O[nm]=[a[k] for a in(e,risk,cost,bs,low)]
    d=D['days'][D['days']>='2015-10-01']; n=len(d); n20=int((d<'2020').sum()); f=lambda c,w:(w*(s[c]-s['T-bills'])).reindex(d)
    cr=(s['crash orders cautious']-.1*s['T-bills']).reindex(d); rs=f('fund reserve cautious',.2); sh=f('SHRIX cautious',.1)
    def fill(z): z=z.values.copy(); m=np.isfinite(z); g=z[m]-z[m].mean(); z[m]=g; z[:n20]=np.resize(g,n20); return np.where(np.isfinite(z),z,0)
    cr,rs,sh=map(fill,(cr,rs,sh)); z=np.zeros(4*n)
    def mix(a,ex,m,sd):
        e,r,c,b,l=O['M200' if a[0]=='2' else 'MINT']; w=a[1]; y=w*e; y=y.copy(); y[3::4]+=ex; return dict(e=y,risk=w*r,cost=w*c+.0001,b=w*b,low=w*l,m=m,sd=sd)
    P={'MINT':mix(('1',1.),0*cr,0,0),'MINT+200':mix(('2',1.),0*cr,0,0),'GROWTH':mix(('2',.9),cr,.5,.3),'CORE':mix(('2',.6),cr+rs+sh,.5+.1+.3,(.3**2+.06**2+.18**2)**.5),'FULL+CRASH':mix(('2',1.),cr,.5,.3)}
    return P,n,n20,(O['MINT'][0],O['MINT'][1])
def lam(base,n,n20,L,T=2.65):
    """charge per unit of risk so that full MINT compounds at L (array)"""
    e,r=base; w=np.r_[np.full(4*n,.5/(4*n))]; w=w.copy(); w[4*n20:]+=.5/(4*(n-n20)); g=lambda l:1460*float((w*np.log1p(e+T/146000-l*r/1460)).sum())
    a,b=0.,2.; ga,gb=g(a),g(b); return a+(ga-np.log1p(np.asarray(L)/100))*(b-a)/(ga-gb)
@njit(cache=True)
def run(e,risk,cost,b,low,st,LB,lm,add,T,kind,par,pj,jump,death,lam0,inside,every,seed,band,cm):
    """kind 0 constant k=par0; 1 floor L=par0,m=par1; 2 PF2: 2(par0-fall)/par0 with 180-day high; 3 floor with daily steps. every= steps between checks. Returns end log wealth, worst fall at daily closes, fall incl lows, mean fall, mean size, share under .1, cost"""
    P,Bk=st.shape; O=np.zeros((P,8)); N=Bk*LB; np.random.seed(seed); t4=T/146000
    for p in range(P):
        W=H=Hd=1.; k=par[0] if kind==0 else 0.; 
        if kind==1: k=min(1.,par[1]*par[0])
        if kind==2: k=1.
        pend=k; mx=mi=sf=sk=sl=sc=0.; tau=-np.log(max(np.random.random(),1e-12))/death*1460 if death>0 else 1e18; win=np.ones(720) ; j=0
        for bq in range(Bk):
            s0=st[p,bq]
            for q in range(LB):
                i=s0+q; l=lm[p] if j<tau else lam0
                x=e[i]-l*risk[i]/1460+add[p]/146000
                if pj>0 and np.random.random()<pj/1460: x+=jump*b[i]
                d=pend-k
                if abs(d)>band or (pend==0 and k>0) : c=abs(d)*cost[i]*cm; k=pend
                else: c=0.
                if inside: 
                    f=1-W*(1+k*low[i])/H
                    if f>mi: mi=f
                R=t4+k*x-c; W0=W; W*=1+R; 
                if W<=1e-9: W=1e-9
                k=k*(1+t4+x)/(1+R); 
                if k<0: k=0.
                if W>H: H=W
                f=1-W/H; mi=max(mi,f); sc+=c; sk+=k; sl+=k<.1
                if j%4==3:
                    if W>Hd: Hd=W
                    fd=1-W/Hd; mx=max(mx,fd); sf+=fd
                if kind==2: win[j%720]=W
                if j%every==every-1:
                    if kind==0: pend=par[0]
                    elif kind==1: pend=min(1.,max(0.,par[1]*(W-(1-par[0])*H)/W))
                    else: pend=min(1.,max(0.,2*(par[0]-(1-W/win.max()))/par[0]))
                j+=1
        O[p,0]=np.log(W); O[p,1]=mx; O[p,2]=mi; O[p,3]=sf/(N/4); O[p,4]=sk/N; O[p,5]=sl/N; O[p,6]=sc; O[p,7]=k
    return O
class Sim:
    def __init__(s,port='MINT',paths=3000,mu=14.,sd=4.6,LBd=91,T=2.65,seed=1,pj=0.,jump=-.5,death=0.,dead=0.,since=None,inside=False,cm=1.,PP=None):
        P,n,n20,base=PP or pools(); s.p=P[port]; rng=np.random.default_rng(seed); s.LB=int(round(LBd*4)); Bk=int(np.ceil(14600/s.LB)); 
        half=rng.random((paths,Bk))<.5; hi=4*n-s.LB; a=rng.integers(0,hi//4+1 if s.LB>=4 else hi+1,(paths,Bk)); b=rng.integers(n20,hi//4+1,(paths,Bk)) if s.LB>=4 else rng.integers(4*n20,hi+1,(paths,Bk)); s.st=np.where(half,a,b)*(4 if s.LB>=4 else 1)
        s.L=rng.normal(mu,sd,paths); s.lm=lam(base,n,n20,s.L,2.65); s.l0=float(lam(base,n,n20,2.65*1.0134+dead,2.65)); s.add=rng.normal(s.p['m'],s.p['sd'],paths) if s.p['sd']>0 else np.zeros(paths); s.a=(T,pj,jump,death,inside,cm)
        w=np.full(4*n,.5/(4*n)); w[4*n20:]+=.5/(4*(n-n20)); x=s.p['e']; m=(w*x).sum(); s.var=float(1460*(w*(x-m)**2).sum()); s.exc=float(1460*(w*(x-np.mean(s.lm)*s.p['risk']/1460)).sum()+s.p['m']/100); s.kelly=s.exc/s.var
    def go(s,kind,*par,every=1,band=.02,cm=None):
        T,pj,jump,death,ins,c=s.a; p=s.p; return run(p['e'],p['risk'],p['cost'],p['b'],p['low'],s.st,s.LB,s.lm,s.add,T,kind,np.array(par+(0.,),float),pj,jump,death,s.l0,ins,every,7,band,c if cm is None else cm)
    def curve(s,ks=None,**k): ks=np.r_[.02,.05,.1,.15,.2,.25,.3,.35,.4,.5,.6,.7,.8,.9,1.] if ks is None else ks; return ks,[s.go(0,x,**k) for x in ks]
YR=3640/365
def summ(o): r=100*(np.exp(o[:,0]/YR)-1); return dict(mid=np.median(r),p5=np.quantile(r,.05),p95=np.quantile(r,.95),meanW=100*(np.exp(o[:,0]).mean()**(1/YR)-1),fmid=100*np.median(o[:,1]),f80=100*np.quantile(o[:,1],.8),f95=100*np.quantile(o[:,1],.95),f99=100*np.quantile(o[:,1],.99),avgfall=100*o[:,3].mean(),size=o[:,4].mean(),stuck=100*o[:,5].mean(),stuckp=100*(o[:,5]>.5).mean(),cost=100*o[:,6].mean()/YR,loss=100*(o[:,0]<0).mean(),in95=100*np.quantile(o[:,2],.95))
def match(f,ks,C,key):
    """constant size with the same `key`; interpolated size and its statistics"""
    S=[summ(c) for c in C]; v=np.array([x[key] for x in S]); t=f[key]; 
    if t>v.max(): return None
    k=float(np.interp(t,v,ks)); return k,{q:float(np.interp(k,ks,[x[q] for x in S])) for q in S[0]}
