"""years until the swing forecast is known to be better: two errors, one market alone and the pool; half-year blocks"""
from learner2 import *; import warnings; warnings.filterwarnings('ignore')
D=dev()
for kd in FAM:
    Ms=[prep(M) for M in D.values() if M['kind']==kd]; ppy=Ms[0]['ppy']; cal,X,Y,DN=stack2(Ms,5,0 if kd in('share','coin') else 1); Ws,FF=learn(X.astype(float),Y.astype(float),DN,TW2,.5**(1/(5*ppy)),60.,10.,5,np.ones(len(N2))); A=np.zeros(NH);B=np.zeros(NH);one=[];q_all=[]
    for j,M in enumerate(Ms):
        v=swing(M,cal,FF,j); f=pd.Series(np.r_[M['r'][1:]**2,np.nan]).rolling(5).mean().shift(-4).values; ok=np.isfinite(f)&(f>0)&np.isfinite(M['v'])&np.isfinite(v); ok[:M['s0']]=False; a=np.zeros(len(v)); x=f[ok]/M['v'][ok]**2; y=f[ok]/v[ok]**2; a[ok]=(np.log(M['v'][ok]**2)+x/x.mean())-(np.log(v[ok]**2)+y/y.mean())+np.log(x.mean())-np.log(y.mean())
        s=np.bincount(M['per'],a,minlength=NH); c=np.bincount(M['per'],ok,minlength=NH); A+=s; B+=c; k=c>60
        if k.sum()>6: h=s[k]/c[k]; one.append(4/(h.mean()/h.std())**2/2)
    k=B>60; h=A[k]/B[k]; print(kd,'forecast gain',(A.sum()/B.sum()).round(3),'one market: years to two errors, middle',np.median(one).round(1),'; pool',(4/(h.mean()/h.std())**2/2).round(2),'; half-years above zero',(h>0).mean().round(2),f'{k.sum()}')
