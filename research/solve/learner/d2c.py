"""design 2: pooled learner over 100 clones by sign-free grade, or by money; years to know. Works on half-year sums of d2a"""
from d2a import *
def arr(R,f,kd):
    Q=[(A[f].astype(float),ppy,m) for m,k,ppy,A in R if k==kd]; Q=[q for q in Q if q[0][0,5].sum()/q[1]>=1 and q[0][I0,1].sum()>0]; return np.array([q[0] for q in Q]),np.array([q[1] for q in Q]),[q[2] for q in Q]
def grade(s,ppy,S,a=1.):
    """s: ..,6 sums -> reward a year; S = assumed reward of a unit of trend risk"""
    n=np.maximum(s[...,5,:],1); sd=np.sqrt(np.maximum(s[...,1,:]/n,1e-12)); return None
def learn2(Z,ppy,mode,S=.5,start=0):
    """Z markets x clones x 6 x half-years. Each half-year use the clone with the best pooled grade of all earlier half-years (E1 until two are known). Returns chosen path"""
    T=Z.shape[3]; tot=np.zeros(Z.shape[:3]); ch=[]; known=0
    for t in range(T):
        n=tot[:,:,5]; ok=n[:,0]>=ppy[0]*.75
        if known>=2 and ok.sum()>=3:
            z=tot[ok]; N=z[:,:,5]; sd=np.sqrt(z[:,:,1]/N+1e-12); sd=np.maximum(sd,1e-6); cost=z[:,:,2]/N; g=((S/ppy[0]**.5*z[:,:,3]/N*1.25-cost) if mode=='free' else (z[:,:,0]/N-cost))/sd; g=(g*N).sum(0)/N.sum(0); k=int(g.argmax())
        else: k=I0
        ch.append(k); tot+=Z[:,:,:,t]; known+=Z[:,0,5,t].sum()>0
    return ch
def gain(Z,ppy,ch):
    """half-year gains at equal swing of the path against E1, points; one extra change of holdings charged when the clone changes"""
    T=Z.shape[3]; X=np.stack([Z[:,ch[t],:,t] for t in range(T)],2); B=Z[:,I0]; O=[]
    f=lambda s:np.sqrt(np.maximum(s[:,1].sum(1)/s[:,5].sum(1)-(s[:,0].sum(1)/s[:,5].sum(1))**2,1e-12))
    sw=np.array([0]+[ch[t]!=ch[t-1] for t in range(1,T)]); sa,sb=f(X),f(B); c=X[:,2]+sw*.1*X[:,2].mean(1,keepdims=True); q=10*ppy[:,None]**.5/ppy[:,None]; D=((X[:,0]-c)/sa[:,None]-(B[:,0]-B[:,2])/sb[:,None])*10/ppy[:,None]**.5; return D,B[:,5]/ppy[:,None]
def est(D,Y):
    y=Y.sum(0); d=D.sum(0); g=d.sum()/y.sum(); e=(d-g*y)/y.sum(); m=(y>0).sum(); return g,(e**2).sum()**.5*(m/(m-1))**.5
if __name__=='__main__':
    R=pickle.load(open(W+'d2a.pkl','rb'))
    for f in 'BG':
        for kd in FAM:
            Z,ppy,_=arr(R,f,kd)
            for mode in('free','money'):
                ch=learn2(Z,ppy,mode); D,Y=gain(Z,ppy,ch); g=est(D,Y); q=sorted(set(ch[i] for i in range(NH) if Y[:,i].sum()>0),key=ch.index); print(f,kd,mode,'gain %.3f (%.3f)'%g,'clones used',len(q),'last',C[ch[-3]],flush=True)
            # years to know: per half-year pooled difference clone-E1 of the grade parts, money against sign-free
            N=Z[:,:,5]; sd=np.sqrt(Z[:,:,1].sum(2)/N.sum(2)); out={}
            for mode in('free','money'):
                for who in('pool','one'):
                    x=((.5/ppy[:,None,None]**.5*1.25*Z[:,:,3] if mode=='free' else Z[:,:,0])-Z[:,:,2])/sd[:,:,None]; 
                    if mode=='free': # sd is learnt too: half-year's own sd
                        sh=np.sqrt(Z[:,:,1]/np.maximum(N,1)); sh=np.where(sh>0,sh,np.nan); x=np.nan_to_num(((.5/ppy[:,None,None]**.5*1.25*Z[:,:,3])-Z[:,:,2])/sh)
                    d=x-x[:,I0:I0+1]; y=N[:,0]/ppy[:,None]; use=y.sum(0)>0
                    if who=='pool': h=(d.sum(0)/y.sum(0))[:,use]; t=(h.mean(1)/(h.std(1)*2**.5+1e-9))
                    else: ok=y>.4; t=np.array([(d[j][:,ok[j]].mean(1)/(d[j][:,ok[j]].std(1)*2**.5+1e-9)/.5) for j in range(len(Z)) if ok[j].sum()>8]); t=np.nanmedian(np.abs(t),0)
                    if who=='pool': t=h.mean(1)/h.std(1).clip(1e-9)*2**.5
                    k=[i for i in range(len(C)) if i!=I0]; out[mode,who]=np.median(4/np.maximum(t[k]**2,1e-6))
            print('   years until the middle clone is told from E1 by two errors:',{a+' '+b:float(round(v,2)) for (a,b),v in out.items()})
