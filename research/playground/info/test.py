from core import *
W,V,_=mint(P6[:-1]); W0,_v=base.btc(R); print('equal to base.btc, largest gap',np.abs(W-W0).max(),len(SW),'real switch-ons')
import time; rng=np.random.default_rng(1); t=time.time()
for w in'ABC':
    for p in(.05,.1,.2,.4): print(w,p,'scale',round(fair(w,p),2),end=' ')
    # calibration of the filter and zero mean move
    c=fair(w,.2); S=spec(w,c); C=[]; M=[]
    for i in range(1500):
        k=0 if i%2 else rng.choice([1,2,3],p=FM); r,sg,mu,d=future(rng,w,k,c,.03); o=filt(r,sg,.03,*S); C.append((o[120,0],k==0,o[60,0])); M.append((k==0,mu.sum()/.03))
    C=np.array(C,float); M=np.array(M,float); print('\n move',M[M[:,0]==1,1].mean()*.2+M[M[:,0]==0,1].mean()*.8); b=np.digitize(C[:,0],[.1,.25,.5,.75,.9]); print([(round(C[b==j,0].mean(),2),round(C[b==j,1].mean(),2),int((b==j).sum())) for j in range(6)])
print(time.time()-t)
