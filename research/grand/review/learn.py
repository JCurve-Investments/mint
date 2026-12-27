"""Own learner on the stored monthly panel: do books learned from 'direction' and 'scaled return' move together, and is there a pay difference? Closed-form ridge, own rule."""
import numpy as np,pandas as pd,json
z=pd.read_pickle('/home/user/w/run/learn/panel_main.pkl');assert z['end'].max()<pd.Timestamp('2025-07-01')
y=z['ret']/z['v'];y=y-z['B']*z['fac'][:,None];X=z['X'];ok=np.isfinite(y)&np.isfinite(X).all(2);tr=np.asarray(z['train'],bool);yr=z['date'].year.values
X=np.where(ok[...,None],X,np.nan);X=np.nan_to_num(X-np.nanmean(X,1,keepdims=True));y=np.where(ok,y,0);T,N,K=X.shape;R={'panel':[T,N,K]}
s=np.where(X[...,1]<0,-1,1);c2=2*z['cost'];lab=dict(direction=np.sign(y),scaled=np.clip(y,-3,3),pays=np.where(s*y*z['v']-c2>0,.5,-.5))
def book(l,A,B,flip=False):
    H=np.zeros((T,N));Z=X.copy()
    if flip: Z=np.concatenate([Z*s[...,None],np.ones((T,N,1))],2)
    for Y in range(2005,2026):
        t=np.flatnonzero(yr==Y);a=ok[:t[0]-1]&A;Q=Z[:t[0]-1][a];b=np.linalg.solve(Q.T@Q+.05*len(Q)*np.eye(Q.shape[1]),Q.T@l[:t[0]-1][a]);H[t]=(Z[t]@b)/np.sqrt(((Q@b)**2).mean())
    H*=s if flip else 1;H=np.where(ok&B,np.clip(H,-2,2),0);w=H/np.where(np.isfinite(z['v']),z['v'],1);pay=(H*y).sum(1)-(np.abs(np.diff(w,axis=0,prepend=0))*z['cost']).sum(1);return (pay/np.maximum((ok&B).sum(1),1))[yr>=2005]
for nm,A,B in(('main',tr,~tr),('swapped',~tr,tr)):
    P={k:book(v,A,B,k=='pays') for k,v in lab.items()};D=pd.DataFrame(P);R[nm]=dict(sharpe={k:round(float(v.mean()/v.std()*12**.5),2) for k,v in P.items()},corr=D.corr().round(2).values[np.triu_indices(3,1)].tolist())
json.dump(R,open('learn.json','w'),default=float);print(R)
