from lib import *
I=targets(M); h0,L0,Q0=hedge(M,I); w=win('2016-01-01')
print('terms: min / 1% multiple of price that closes the short, cover min, return since 2020, closings')
for n,k in {'as built':{},'coins valued 80%, demand 5%':dict(hair=.8,mm=.05),'transfers 72h':dict(delay=72),'transfers 240h':dict(delay=240),'both':dict(hair=.8,mm=.05,delay=72)}.items():
    h,L,Q=hedge(M,I,**k); print(n,[round(float(np.quantile(Q.mult_close[w],z)),2) for z in(0,.01,.05)],round(Q.cover[w].min(),2),round(cagr(h[win('2020-01-01')]),2),L.closed.iloc[-1])
days=np.flatnonzero(w&(Q0.q0.values>.05)); short=Q0.q0.values
D=days[np.linspace(0,len(days)-31,50).astype(int)]
for lab,mult,back in(('jump 1.5 stays',1.5,None),('jump 1.75 stays',1.75,None),('jump 2.0 stays',2.,None),('jump 2.6 stays',2.6,None),('jump 2.6 gone in 1 hour',2.6,1),('jump 2.6 gone after 20 hours',2.6,20)):
    o=[];cl=[]
    for d in D:
        N=copy.copy(M); N.p=M.p.copy(); N.H=M.H.copy(); N.L=M.L.copy(); i=24*d+3; j=len(N.p) if back is None else i+1+back
        N.p[i+1:j]*=mult; N.H[i]=max(N.H[i],N.p[i+1]); N.H[i+1:j]*=mult; N.L[i+1:j]*=mult
        if back: N.H[j-1]=max(N.H[j-1],N.p[j-1])
        h,L,Q=hedge(N,I); o.append(L.E.values[d+30]/L0.E.values[d+30]-1); cl.append(L.closed.values[d+30])
    o=100*np.array(o); print(lab,'closed in',np.mean(np.array(cl)>0),'account after 30 days vs no jump: mean %.1f worst %.1f; when closed mean %.1f'%(o.mean(),o.min(),o[np.array(cl)>0].mean() if max(cl)>0 else 0))
print('same jumps, signal held at the old targets (I fixed), so the trend does not react')
