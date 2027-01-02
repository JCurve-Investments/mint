"""development of design 2: 100 clones a market, graded by money and by three grades without the sign of the move"""
from score import *; import time,itertools
SP=(5,10,20,40,80); SH=(.5,1.,1.5,2.); BD=(.05,.1,.2,.3,.45); C=list(itertools.product(SP,SH,BD)); I0=C.index((20,1.,.2))
def w_of(M,h,p):
    v=ew(M['r'],.5**(1/h))*M['ppy']**.5; lr=M['tg']/.7; z=np.fmax(v,1e-4)/lr; return np.minimum(.7*z**-p,1.)
@njit(cache=True)
def stats(H,u,cs,per,s0,NH_):
    """half-year sums of: h u, (h u)^2, |dh| cost, h |u|, h (in position) """
    n=len(H)-1; O=np.zeros((6,NH_))
    for i in range(s0,n):
        x=H[i]*u[i]; t=abs(H[i]-H[i-1])*cs[i]; q=per[i]; O[0,q]+=x; O[1,q]+=x*x; O[2,q]+=t; O[3,q]+=H[i]*abs(u[i]); O[4,q]+=H[i]; O[5,q]+=1
    return O
def clones(M,form):
    A=np.zeros((len(C),6,NH),np.float32)
    for a,(h,p) in enumerate(itertools.product(SP,SH)):
        w=w_of(M,h,p)
        for b,bd in enumerate(BD): A[a*len(BD)+b]=stats(hold(M,form,w,bd),M['u'],M['cs'],M['per'],M['s0'],NH)
    return A
if __name__=='__main__':
    D=dev(); R=[]; t=time.time()
    for i,(m,M) in enumerate(D.items()):
        M=prep(M); R.append((m,M['kind'],M['ppy'],{f:clones(M,f) for f in 'BG'}))
        if i%100==0: print(i,round(time.time()-t),flush=True)
    pickle.dump(R,open(W+'d2a.pkl','wb'))
