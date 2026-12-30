"""Three architectures on made-up markets. Everything is learned on bank 1, scored on bank 2 (net of a charge for moving money between specialists).
python3 -B arch.py <asset>"""
import sys; from spec import *; import matrix,runw,worlds as Wd
from sklearn.ensemble import HistGradientBoostingRegressor as GB
a=sys.argv[1]; N=runw.SP(a); K=len(N); yr=YR[a]; rng=np.random.default_rng(0); iE=N.index('E1'); iC=0
def get(b): D=matrix.load(a,b,('Y','X','H','Q','M')); return D
A,B=get(1),get(2); wr={b:np.load(f'/tmp/in/rw_{a}_{b}.npy') for b in(1,2)}; RC=Wd.recipes(a,extra=220); DM=list(Wd.dims(a)); H=20 if a=='btc' else 14; STEP=5
def lev(D,d): j=DM.index(d); return np.array([RC[i][j] for i in D['M'][:,0]])
FEEM=.0012 if a=='btc' else .0005; SZ=.5
def run(D,alloc):
    """alloc [world, day, specialist] shares decided at the start of the day, sum 1"""
    c=np.abs(np.diff(alloc,axis=1,prepend=alloc[:,:1])).sum(2)*SZ*FEEM; return (alloc*D['Y']).sum(2)-c
def falls(r): e=np.cumprod(1+np.clip(r,-.95,None),1); return 100*(1-e/np.maximum(np.maximum.accumulate(e,1),1)).max(1)
def logr(r): return 100*np.log1p(np.clip(r,-.95,None)).mean(1)*yr
def wq(x,w,q=.5): i=np.argsort(x); c=np.cumsum(w[i]); return x[i][np.searchsorted(c,q*c[-1])]
class Rival:
    def __init__(s,D,w):
        s.w=w; s.D=D; c=D['Y'][:,:,iC]; e=D['Y'][:,:,iE]; s.ks=np.array([0,.2,.4,.6,.8,1,1.25,1.6]); s.L=[(logr(c+k*(e-c)),falls(c+k*(e-c)),(c+k*(e-c)).std(1)) for k in s.ks]
        s.f=[wq(l[1],w) for l in s.L]; s.f9=[wq(l[1],w,.9) for l in s.L]; s.v=[(w*l[2]**2).sum()**.5 for l in s.L]; s.rec=D['M'][:,0]
    def gain(s,r):
        x,f,v=logr(r),falls(r),r.std(1); w=s.w; O={}
        for nm,ref,val in(('fall',s.f,wq(f,w)),('f90',s.f9,wq(f,w,.9)),('swing',s.v,(w*v**2).sum()**.5)):
            j=min(max(np.searchsorted(ref,val),1),len(s.ks)-1); t=(val-ref[j-1])/max(ref[j]-ref[j-1],1e-9); d=x-((1-t)*s.L[j-1][0]+t*s.L[j][0]); m=(w*d).sum(); g=pd.DataFrame(dict(r=s.rec,x=w*(d-m))).groupby('r').x.sum(); O[nm]=(m,(g**2).sum()**.5)
        return dict(ret=(w*x).sum(),fall=wq(f,w),f90=wq(f,w,.9),lose=100*(w*(x<0)).sum(),**{k+q:v[i] for k,v in O.items() for i,q in enumerate(('_gain','_err'))})
def hold_(al,step=STEP): i=np.arange(al.shape[1])//step*step; return al[:,i]
def smooth(P,t,base=None):
    """predicted yearly return per specialist -> shares (soft choice)"""
    z=np.exp(np.clip((P-P.max(2,keepdims=True))/t,-50,0)); return z/z.sum(2,keepdims=True)
if __name__=='__main__':
    T=B['Y'].shape[1]; W={'equal':np.full(len(B['Y']),1/len(B['Y'])),'realistic':wr[2]}; WA={'equal':np.full(len(A['Y']),1/len(A['Y'])),'realistic':wr[1]}; out=[]
    RV={k:Rival(B,w) for k,w in W.items()}
    def add(n,al):
        r=run(B,al) if al.ndim==3 else al
        for k in W: out.append(dict(form=n,weights=k)|RV[k].gain(r))
    one=lambda v: np.broadcast_to(np.asarray(v,np.float32),(len(B['Y']),T,K))
    for i,n in enumerate(N): add('only '+n,one(np.eye(K)[i]))
    YA=A['Y']; LA=np.log1p(np.clip(YA,-.95,None)); 
    # ORACLES: hidden phase of the day (never observable), with and without the generator's fixed settings; best specialist by training mean
    pa,pb=lev(A,'path'),lev(B,'path'); ph=lambda D,S: D['H'].astype(int)
    def oracle(keyA,keyB,wA=None):
        n=max(keyA.max(),keyB.max())+1; M=np.zeros((n,K)); C=np.bincount(keyA.ravel(),minlength=n)
        for i in range(K): M[:,i]=np.bincount(keyA.ravel(),LA[:,:,i].ravel(),n)
        M/=np.maximum(C[:,None],1); b=M.argmax(1); return np.eye(K,dtype=np.float32)[b[keyB]],b
    sa,sb=A['H'].astype(int)+1,B['H'].astype(int)+1
    ab=lambda x,s: x*3+s
    al,b=oracle(sa,sb); add('oracle: direction',al); print('direction oracle picks',[N[i] for i in b])
    al,_=oracle(np.repeat(pa[:,None],T,1),np.repeat(pb[:,None],T,1)); add('oracle: kind of path',al)
    al,_=oracle(ab(pa[:,None],sa),ab(pb[:,None],sb)); add('oracle: direction+path',al)
    d3=lambda D: lev(D,'swing')*4+lev(D,'duration'); al,_=oracle(ab(pa[:,None]*12+d3(A)[:,None],sa),ab(pb[:,None]*12+d3(B)[:,None],sb)); add('oracle: direction+path+swing+duration',al)
    for z in(5,20,60):
        s2=np.concatenate([np.ones((len(sb),z),int),sb[:,:-z]],1); s1=np.concatenate([np.ones((len(sa),z),int),sa[:,:-z]],1); al,_=oracle(ab(pa[:,None],s1),ab(pb[:,None],s2)); add(f'oracle told {z} days late',al)
    # SELECTOR: predicts each specialist's next H days from what is visible
    days=np.arange(5,T-H,11); C=np.concatenate([np.zeros((len(LA),1,K)),np.cumsum(LA,1)],1); tgt=(C[:,days+H]-C[:,days])*yr/H; X=A['X'][:,days].reshape(-1,A['X'].shape[2]); G=tgt.reshape(-1,K); dg=np.arange(0,T,STEP); XB=B['X'][:,dg].reshape(-1,B['X'].shape[2])
    for nm,w in WA.items():
        sw=np.repeat(w,len(days)); sw=sw/sw.mean(); keep=rng.random(len(X))<130000/len(X); P=np.zeros((len(XB),K),np.float32)
        for i in range(1,K):
            m=GB(max_iter=150,learning_rate=.05,max_leaf_nodes=16,min_samples_leaf=400,l2_regularization=50.).fit(X[keep],np.clip(G[keep,i]-G[keep,iE],-8,8),sample_weight=sw[keep]) if i!=iE else None; P[:,i]=m.predict(XB) if m else 0
        m=GB(max_iter=150,learning_rate=.05,max_leaf_nodes=16,min_samples_leaf=400,l2_regularization=50.).fit(X[keep],np.clip(G[keep,0]-G[keep,iE],-8,8),sample_weight=sw[keep]); P[:,0]=m.predict(XB); P=P.reshape(len(B['Y']),len(dg),K); np.save(f'/tmp/in/pred_{a}_{nm}.npy',P)
        for t in(.03,.1,.3):
            al=smooth(P,t)[:,np.arange(T)//STEP]; add(f'selector({nm}) t={t}',al)
        z=np.eye(K,dtype=np.float32)[P.argmax(2)][:,np.arange(T)//STEP]; add(f'selector({nm}) best only',z)
    # FIXED MIX: long-only shares, chosen on bank 1 to maximise return at a given size of risk
    from scipy.optimize import minimize
    for nm,w in WA.items():
        mu=(w[:,None]*LA.mean(1)*yr).sum(0); X0=YA-YA[:,:,:1]; S=np.zeros((K,K))
        for j in range(0,len(YA),50): z=X0[j:j+50]; S+=np.einsum('i,itk,itl->kl',w[j:j+50],z,z)/T*yr
        S=(S+S.T)/2; ex=mu-mu[0]+.5*np.diag(S)
        for lam in(2.,6.):
            f=lambda v:-(v@ex-lam/2*v@S@v); s=minimize(f,np.full(K,1/K),jac=lambda v:-(ex-lam*S@v),bounds=[(0,1)]*K,constraints=dict(type='eq',fun=lambda v:v.sum()-1),method='SLSQP'); print('mix',nm,lam,{N[i]:round(float(s.x[i]),2) for i in range(K) if s.x[i]>.01}); add(f'mix({nm},{lam:.0f})',one(s.x))
    eq=np.zeros(K); eq[[N.index(x) for x in('E1','slow','breakout','dips','recovery','crash')]]=1/6; add('equal six',one(eq))
    O=pd.DataFrame(out); O.to_csv(f'out_arch_{a}.csv',index=False,float_format='%.3f'); pd.set_option('display.width',240,'display.max_rows',200)
    for k,g in O.groupby('weights'): print(a,k); print(g.drop(columns='weights').set_index('form').round(2).to_string())
