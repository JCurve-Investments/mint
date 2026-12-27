from core import FM,np,pd
from scipy.optimize import linprog
import sys
rb=np.random.default_rng(7)
def load(w,p):
    D=pd.read_pickle(f'/tmp/pg_info/{w}_{p}.pkl'); z=np.load(f'/tmp/pg_info/{w}_{p}.npz'); return D,z['B'],z['S']
def GF(D,x):
    x=np.asarray(x,float); x=x.reshape((-1,4)+x.shape[1:]); return x[:,0],np.tensordot(x[:,1:],FM,(1,0)) if x.ndim==2 else np.einsum('ijk,j->ik',x[:,1:],FM)
def mix(g,f,t):
    """best mixture of policies with trend profit t: weights"""
    r=linprog(-f,A_eq=[g],b_eq=[t],A_ub=[np.ones(len(g))],b_ub=[1.]); return r.x if r.status==0 else None
def frontier(G,F,targets):
    """two-fold: choose on one half, measure on the other. G,F [prefix,policy]. Returns per-prefix G and F of the chosen mixture for each target"""
    n=len(G); o=np.full((len(targets),2,n),np.nan); h=np.arange(n)//2%2
    for a in(0,1):
        g,f=G[h==a].mean(0),F[h==a].mean(0)
        for j,t in enumerate(targets):
            x=mix(g,f,t)
            if x is not None: o[j,0,h!=a]=G[h!=a]@x; o[j,1,h!=a]=F[h!=a]@x
    return o
def boot(fn,n,k=400): v=np.array([fn(rb.integers(0,n,n)) for _ in range(k)]); return v.std(0)
def saving(G,F,Gm,Fm):   # points of false loss saved against MINT shrunk to the same trend profit
    fn=lambda i:F[i].mean()-Fm[i].mean()*G[i].mean()/Gm[i].mean(); n=len(G); return fn(np.arange(n)),boot(fn,n)
def eqs(D,nm,p,S=None):
    """gain at equal swing, points an episode, whole mix"""
    wt=np.r_[p,(1-p)*FM]; m=D.mint.values.reshape(-1,4)@wt; ms=D.mint_s.values.reshape(-1,4)@wt; x=D[nm].values.reshape(-1,4)@wt; xs=D[nm+'_s'].values.reshape(-1,4)@wt
    fn=lambda i:x[i].mean()*(ms[i].mean()/xs[i].mean())**.5-m[i].mean(); return fn(np.arange(len(m))),boot(fn,len(m))
if __name__=='__main__':
    out=[]; cur=[]
    for w in'ABC':
        for p in(.05,.1,.2,.4):
            D,B,_=load(w,p); Gm,Fm=GF(D,D.mint); n=len(Gm); g,f=Gm.mean(),Fm.mean(); T=[g*x for x in(.3,.5,.7,.8,.9,1.)]
            P,Q=GF(D,B[...,:-1].reshape(len(B),-1)); fr=frontier(P,Q,T); P0,Q0=GF(D,B[...,-1].reshape(len(B),-1)); up=frontier(P0,Q0,T)
            r=dict(world=w,p=p,G=g,G_se=Gm.std()/n**.5,F=f,F_se=Fm.std()/n**.5,rev=D.mint[D.k==1].mean(),dec=D.mint[D.k==2].mean(),side=D.mint[D.k==3].mean())
            for j,x in enumerate((.3,.5,.7,.8,.9,1.)):
                cur.append(dict(world=w,p=p,kept=x,mint_false=f*x,best_false=fr[j,1].mean(),best_trend=fr[j,0].mean()/g,bound_false=up[j,1].mean()))
            for nm,z in(('frontier90',fr[4]),('bound90',up[4]),('frontier100',fr[5])):
                if np.isfinite(z).all(): r[nm],r[nm+'_se']=saving(z[0],z[1],Gm,Fm)
            for nm in('f1','f1h','f1d','wait3','wait7','wait14'):
                a,b=GF(D,D[nm]); r[nm+'_G']=a.mean()/g; r[nm+'_F']=b.mean(); r[nm],r[nm+'_se']=saving(a,b,Gm,Fm); r[nm+'_eq'],r[nm+'_eqse']=eqs(D,nm,p)
                top=Gm>=np.quantile(Gm,.9); r[nm+'_top']=a[top].sum()/Gm[top].sum()
                if nm=='f1': z=frontier(P,Q,[a.mean()])[0]; r['front_at_f1'],r['front_at_f1_se']=saving(z[0],z[1],Gm,Fm)
            out.append(r)
    O=pd.DataFrame(out).round(3); O.to_csv('out/frontier_summary.csv',index=False); C=pd.DataFrame(cur).round(3); C.to_csv('out/frontier_curve.csv',index=False)
    pd.set_option('display.width',250,'display.max_columns',60); print(O.set_index(['world','p']).T.to_string()); print(C[C.p==.2].to_string())
