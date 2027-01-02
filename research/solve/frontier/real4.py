"""B4R on MINT's real days in their real order, every start month, five-year stretches and the whole; sizes taken from the simulation"""
from b4 import *
with contextlib.redirect_stdout(io.StringIO()): import roads as R
for plan in(.14,.10,None):
    if plan: O,G=R.prep(plan); f=(.5*(O['MINT']+G)).astype(np.float32)
    else: f=(.5*(R.eb+R.eg)).astype(np.float32)
    n=len(f); f2=np.r_[f,f]
    for w,a,d in(('frontier sizes',.389 if plan!=.10 else .354,.116 if plan!=.10 else .108),('payer sizes',.237 if plan!=.10 else .229,.080 if plan!=.10 else .079)):
        for L,nm in((1825,'5 years inside the record'),(3560,'whole record, every start month, wrapped')):
            s=np.arange(0,n-L,30) if L<3000 else np.arange(0,n,30); M=f2[s[:,None]+np.arange(L)]
            def q(X): W=np.cumprod(1+X,1,dtype=float); dd=(1-W/np.maximum(np.maximum.accumulate(W,1),1)).max(1); return 100*(W[:,-1]**(365/L)-1),100*dd
            r1,d1=q(fixed(M,a,tb)); r2,d2=q(paths(M,d,4,tb)[0]); hi=d1/np.maximum(d2,1e-9); # bring fixed to the same median fall
            lo_,h_=0.,1.
            for _ in range(20): m=(lo_+h_)/2; lo_,h_=(m,h_) if np.median(q(fixed(M,m,tb))[1])<np.median(d2) else (lo_,m)
            r3,d3=q(fixed(M,lo_,tb)); print('plan',plan or 'as it was',w,nm,len(s),'| fixed %.2f / %.2f | B4R %.2f / %.2f (worst %.2f) | fixed at the same median fall %.2f / %.2f (worst %.2f) | gain %.2f, 10-90%% of starts %.2f to %.2f'%(r1.mean(),np.median(d1),r2.mean(),np.median(d2),d2.max(),r3.mean(),np.median(d3),d3.max(),(r2-r3).mean(),*np.quantile(r2-r3,(.1,.9))),flush=True)
