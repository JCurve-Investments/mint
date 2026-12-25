"""Q4: one simulator, one table of worst falls."""
from lib import *
M=D.real(); A=D.account(M,D.mint(M),parts=True); rf=D.rf(M); r=A.total.values; c=rf.values
bv=pd.Series(D.btc_vol(M)[::4],M.days).reindex(A.index).values; gv=pd.Series(D.gold_vol(M),M.days).reindex(A.index).values
risk=np.nan_to_num(np.hypot(.5*A.wb.values*bv,.5*A.wg.values*gv))
@njit
def falls(ix,x,sub,wt,hz,size,cash):
    """ix [B,N]; path return cash+size*(x-cash - sub[b]*wt); worst fall at each horizon"""
    B,N=ix.shape; o=np.empty((B,len(hz))); g=np.empty((B,len(hz)))
    for b in range(B):
        e=0.;pk=0.;f=0.;j=0
        for i in range(N):
            k=ix[b,i]; e+=np.log1p(cash[k]+size*(x[k]-cash[k]-sub[b]*wt[k])); pk=max(pk,e); f=max(f,pk-e)
            while j<len(hz) and i==hz[j]-1: o[b,j]=100*(1-np.exp(-f)); g[b,j]=100*(np.exp(e*365/(i+1))-1); j+=1
    return o,g
B=6000; HZ=np.array([2007,3559,3650]); O={}
q=lambda z:[round(float(np.quantile(z,a)),1) for a in(.5,.05,.95)]
def setup(start):
    s=A.index>=start; x=r[s]; cc=c[s]; w=risk[s]/risk[s].mean(); return x,cc,w,len(x)
def shift(x,target): return np.log1p(x).mean()*365-np.log(1+target)          # yearly log points to remove
def run(start,L,doubt,how,size=1.,target=.14,shape='own',seed=5,B=B):
    x,cc,w,n=setup(start); g=np.random.default_rng(seed); N=3650
    if shape=='own': J=((g.integers(0,n,(B,N//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:N]
    sd=.036 if doubt else 0.; T=target+sd*0
    lv=np.log1p(np.maximum(g.normal(target,.046,B) if doubt else np.full(B,target),-.5)); sub=(np.log1p(x).mean()*365-lv)/365 if target is not None else np.zeros(B)
    wt=np.ones(n) if how=='even' else w
    if shape=='normal':                                                    # same mean and swing, independent
        z=g.standard_normal(400000); z=(z-z.mean())/z.std(); x=x.mean()+x.std()*z; cc=np.full(len(x),c.mean()); wt=np.ones(len(x)); J=g.integers(0,len(x),(B,N)); sub=(np.log1p(x).mean()*365-lv)/365
    return falls(J,x,sub,wt,HZ,size,cc)
# 1. reproduce falls/ 
x,cc,w,n=setup('2015-10-01'); O['real worst fall']=100*mdd(x)
def past(shape,L=91,start='2015-10-01',seed=7):
    x,cc,w,n=setup(start); g=np.random.default_rng(seed)
    if shape=='normal': z=g.standard_normal(400000); z=(z-z.mean())/z.std(); y=x.mean()+x.std()*z; J=g.integers(0,len(y),(B,3650)); return falls(J,y,np.zeros(B),y*0,HZ,1.,y*0)
    J=((g.integers(0,n,(B,3650//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:3650]; return falls(J,x,np.zeros(B),x*0,HZ,1.,x*0)
for k,a in {'normal independent days':('normal',1),'own days random order':('own',1),'own days 91-day blocks':('own',91)}.items(): f,g=past(*a); O['past level, '+k]={'5.5':q(f[:,0]),'9.75':q(f[:,1]),'10':q(f[:,2])}
# 2. which assumption moves the planning number
for start in('2015-10-01','2020-01-01'):
    for how in('even','risk'):
        for doubt in(0,1): f,g=run(start,91,doubt,how); O[f'planning 14%, days since {start[:4]}, Sharpe taken off {how}, doubt {doubt}']={'5.5':q(f[:,0]),'9.75':q(f[:,1]),'10':q(f[:,2]),'middle return':round(float(np.median(g[:,2])),1)}
    f,g=run(start,1,0,'risk'); O[f'planning 14%, days since {start[:4]}, risk, random order (no clusters)']={'5.5':q(f[:,0]),'9.75':q(f[:,1]),'10':q(f[:,2])}
    f,g=run(start,1,0,'even',shape='normal'); O[f'planning 14%, swing since {start[:4]}, normal days']={'5.5':q(f[:,0]),'9.75':q(f[:,1]),'10':q(f[:,2])}
for k,v in O.items(): print(k,v)
# 3. sizes: both record shapes pooled half and half, doubt about the 14%, Sharpe off by risk
T={}
for s in(1.,.8,.6,.4,.2,.1):
    F=[run(st,91,1,'risk',size=s,seed=11+i) for i,st in enumerate(('2015-10-01','2020-01-01'))]; f=np.vstack([a for a,_ in F]); g=np.vstack([a for _,a in F]); T[f'{int(100*s)}%']={'fall 5.5y':q(f[:,0]),'fall 10y':q(f[:,2]),'1 in 5 worse, 5.5y / 10y':[round(float(np.quantile(f[:,j],.8)),1) for j in(0,2)],'return 10y':q(g[:,2]),'2015 shape 10y':q(F[0][0][:,2])[0],'2020 shape 10y':q(F[1][0][:,2])[0]}
    print(s,T[f'{int(100*s)}%'])
O['table']=T; save('q4_falls',O)
