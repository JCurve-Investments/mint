"""Do the pass marks of problems 4, 5 and 6 allow success to be seen? Simulation: about tests only, never evidence of profit."""
import sys; sys.dont_write_bytecode=True; exec(open('/home/user/mint/research/barrier/devil/power.py').read().split("print('A.")[0])
tbd=.04/365; x=xm.values-xm.mean(); sw=x.std()*365**.5; D=365; L=91
def hist(n,yrs):
    T=int(yrs*D); k=T//L+1; s=rng.integers(0,len(x)-L,(n,k)); return x[(s[:,:,None]+np.arange(L)).reshape(n,-1)[:,:T]]
def fall(r): w=np.cumprod(1+r,1,dtype=float); return (1-w/np.maximum(np.maximum.accumulate(w,1),1)).max(1)
def lose(r): n=r.shape[1]//D; return (np.prod(1+r[:,:n*D].reshape(len(r),n,D),2)<1).mean()
# system = size*(MINT noise with ratio S) + income stream of reward q, unlinked, same total ratio choice; planned arithmetic excess fixed at .85*.52*sw (the 10% plan)
N=4000; H=hist(N,10).astype('float32'); Z=rng.standard_normal(H.shape).astype('float32')/D**.5
target=.52*.85*sw; print('swing of MINT',round(sw,3),'planned excess',round(target,3)); base=None; O=[]
print('income reward | new ratio | fall typical (change) | losing year (change)')
for q in(0,.1,.2,.3,.4,.5,.7,1.):
    tot=sqrt(.85**2+q*q); v=target/tot; r=tbd+target/D*1. + v*(.85/tot*H/sw+ q/tot*Z); f,l=np.median(fall(r)),lose(r)
    if base is None: base=(f,l)
    O.append((tot,f,l)); print(f'  {q:.1f} | {tot:.2f} | {100*f:.1f}% ({100*(f/base[0]-1):+.0f}%) | {100*l:.1f}% ({100*(l-base[1]):+.1f})')
O=np.array(O); print('link of typical fall with losing-year chance over these systems',np.corrcoef(O[:,1],O[:,2])[0,1].round(3))
print('\nCan one real stretch show it? share of histories in which the observed fall is a tenth smaller, both systems at the same planned return')
for yrs in(5.5,10,30):
    n=2000; h=hist(n,yrs).astype('float32'); z=rng.standard_normal(h.shape).astype('float32')/D**.5
    for nm,q in(('nothing new: another unlinked coin toss of same ratio',None),('true income reward .5',.5),('true income reward 1',1.)):
        f0=fall(tbd+target/D+target/.85*h/sw)
        if q is None: h2=hist(n,yrs).astype('float32'); f1=fall(tbd+target/D+target/.85*(.95*h/sw+(1-.95**2)**.5*h2/sw))
        else: tot=sqrt(.85**2+q*q); f1=fall(tbd+target/D+target/tot*(.85/tot*h/sw+q/tot*z))
        print(f'  {yrs} years, {nm}: seen in {100*(f1<.9*f0).mean():.0f}%')
print('\nProblem 4 mark: 529 breaks (MINT has far fewer), result t-distributed, mean 0; size 1.5/.5 by a clue with link r')
def mark(n,r,sims=1500,top=10):
    o=[];
    for _ in range(sims):
        y=rng.standard_t(4,n)/2**.5; c=r*(y/y.std())+sqrt(1-r*r)*rng.standard_normal(n); w=np.where(c>np.median(c),1.5,.5); k=y.std()/(w*y).std(); t=np.argsort(-y)[:top]; o.append((1-k*(w*np.minimum(y,0)).sum()/np.minimum(y,0).sum(),k*(w*y)[t].sum()/y[t].sum(),k*(w*y).mean()/y.std()))
    return np.array(o)
for n in(60,529,5000):
    c=mark(n,0.); s=c[:,0].std()
    for r in(0,.05,.1,.15,.2,.3): m=mark(n,r,500); print(f'  n {n} link {r:.2f} (hit rate about {50+100*np.arcsin(r)/np.pi:.0f}%): mean saved {100*m[:,0].mean():.0f}%, passes 10/90 {100*((m[:,0]>=.1)&(m[:,1]>=.9)).mean():.0f}%, and 2 errors over coin toss {100*((m[:,0]>=.1)&(m[:,1]>=.9)&(m[:,0]>c[:,0].mean()+2*s)).mean():.0f}%')
print('\nHow unlike can the observed worst falls of two EQUALLY good systems be (5.5 years, same swing, same ratio)?')
n=4000; a,b0=hist(n,5.5),hist(n,5.5); k=.52
for r in(0,.3,.6): f0,f1=fall(tbd+target/D+target/.85*a/sw),fall(tbd+target/D+target/.85*(r*a+(1-r*r)**.5*b0)/sw); q=f1/f0; print(f'  link {r}: ratio of falls 5/50/95%: {np.quantile(q,[.05,.5,.95]).round(2)}; over 1.3 times in {100*(q>1.3).mean():.0f}%; over 1.9 times in {100*(q>1.9).mean():.0f}%')
