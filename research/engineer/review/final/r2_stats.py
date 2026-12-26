"""Own rulers for section 1-4 of core/REPORT.md; only ledgers' daily returns are taken from the engine."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.dont_write_bytecode=True
from eng import *
M=world(); D=(DAYS>=T(A))&(DAYS<=T(Z)); D2=(DAYS>=T(LG))&(DAYS<=T(Z)); ir=M.ir
I={'m':inputs(M),'l':inputs(M,True),'e':inputs(M,True,True)}; g=lambda i,**k:ret(v2(M,i,**k)).values
gr=lambda x:100*((1+x).prod()**(365/len(x))-1)
def dd(x): e=np.r_[1,np.cumprod(1+x)]; return 100*(1-e/np.maximum.accumulate(e)).max()
def blocks(n,B=1000,L=91,seed=99):
    r=np.random.default_rng(seed)
    for _ in range(B): yield ((r.integers(0,n,n//L+1)[:,None]+np.arange(L))%n).ravel()[:n]
def gain(a,b,c,how):
    xa,xb=a-c,b-c; sa,sb=xa.std(),xb.std()
    if how=='b to a': ka,kb=1,sa/sb              # as coded in core1.pair
    else: m=min(sa,sb); ka,kb=m/sa,m/sb          # as written in REPORT
    return gr(c+ka*xa)-gr(c+kb*xb)
def show(n,a,b,m=D):
    a,b,c=a[m],b[m],ir[m]; o=[n,f'swing whole {100*(a-c).std()*365**.5:.1f} without {100*(b-c).std()*365**.5:.1f}']
    for how in('b to a','as written'):
        z=np.array([gain(a[j],b[j],c[j],how) for j in blocks(len(a))]); q=gain(a,b,c,how); o.append(f'{how}: {q:.2f} ({z.std():.2f}) p {(z<=0).mean():.3f}; null-centred p {((z-q)>=q).mean():.3f}')
    k=(a-c).std()/(b-c).std(); o.append(f'fall whole {dd(a):.1f}, without {dd(b):.1f}, without at equal swing {dd(c+k*(b-c)):.1f}'); print(' | '.join(o),flush=True)
w5=g(I['l']); w6=g(I['e']); show('Q1 6-5',w6,w5)
show('BTC trend',w5,g(inputs(M,True,nob=True))); show('gold',w5,g(inputs(M,True,nog=True))); show('crash',w5,g(I['l'],crash=0)); show('200d',w5,g(I['m'])); show('brake',w5,g(inputs(M,True,brake=9.)))
w2=g(I['m'],crash=0); n2=g(inputs(M,brake=9.),crash=0); show('brake long refined',w2,n2,D2); show('brake long cand5',w5,g(inputs(M,True,brake=9.)),D2); show('corrected brake long cand6',w6,g(inputs(M,True,True,brake=9.)),D2); show('Q1 long 6-5',w6,w5,D2); show('200d long',w5,g(I['m']),D2)
for n,x in(('with',w2),('without',n2)): y=x[D2]; print(n,gr(y),dd(y),(y-ir[D2]).mean()/(y-ir[D2]).std()*365**.5)
# without the three episodes
