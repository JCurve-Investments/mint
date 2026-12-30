"""python3 -B exam.py <bank: exam|adv> <asset> <histories>: frozen forms, one look"""
import sys,pickle; from spec import *; import runw
bank,a,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); off=int(sys.argv[4]) if len(sys.argv)>4 else 0; out=bank+('2' if off else '')
if bank=='exam': sys.path.insert(0,'/home/user/exam6'); import exam6 as E
else: sys.path.insert(0,'adversary'); import adv6 as E
N=runw.SP(a); K=len(N); yr=YR[a]; iE=N.index('E1'); FEEM=.0012 if a=='btc' else .0005; Ms=pickle.load(open(f'/tmp/in/frozen_{a}.pkl','rb')); ix={s:N.index(s) for s in N}; kk=PPD[a]
def soft_(p,T,t): z=np.exp(np.clip((p-p.max(1,keepdims=True))/t,-50,0)); z/=z.sum(1,keepdims=True); return z[np.arange(T)//5]
def forms(Y,X):
    T=len(Y); dg=np.arange(0,T,5); p=np.array([np.zeros(len(dg)) if m is None else m.predict(X[dg]) for m in Ms]).T; o={}
    for nm,t in(('S1',.03),('S2',.1)): al=soft_(p,T,t); o[nm]=(al*Y).sum(1)-np.abs(np.diff(al,axis=0,prepend=al[:1])).sum(1)*.5*FEEM
    e,h,c=Y[:,iE],Y[:,ix['hold']],Y[:,0]; o['H25']=.75*e+.25*h; o['H50']=.5*(e+h); o['T3']=(e+Y[:,ix['slow']]+Y[:,ix['breakout']])/3
    for k in(.1,.25,.4,.55,.7,.85,1.2,1.5,2.): o[f'k{int(100*k)}']=c+k*(e-c)
    for s in N: o['only '+s]=Y[:,ix[s]]
    return o
if __name__=='__main__':
    O=[]; R={}
    for w in E.WORLDS:
        if w[0]!=a[0]: continue
        for h in range(off,off+n):
            W=E.make(w,h); Y,X,ws,q=runw.pack(W); 
            for f,r in forms(Y,X).items():
                r=np.clip(r,-.95,None); x=r-Y[:,0]; L=np.log1p(r); ny=len(r)//int(yr); e=np.r_[0,np.cumsum(L)]; pk=np.maximum.accumulate(e); u=e<pk-1e-12; i=np.arange(len(e)); last=np.maximum.accumulate(np.where(~u,i,0)); yy=L[:ny*int(yr)].reshape(ny,-1).sum(1); dn=np.sqrt((np.minimum(x,0)**2).mean())
                O.append((w,h,f,100*L.mean()*yr,fall(r),r.std()*yr**.5*100,100*np.expm1(yy.min()),100*(yy<0).mean(),x.mean()/max(x.std(),1e-9)*yr**.5,x.mean()/max(dn,1e-9)*yr**.5,(i-last).max()/yr*12))
                if f=='only E1': R[w,h]=r.astype(np.float32)
    pd.DataFrame(O,columns='world h form ret fall sw wyear lossy sharpe sortino under'.split()).to_pickle(f'/tmp/in/{out}_{a}.pkl'); pickle.dump(R,open(f'/tmp/in/{out}_{a}_e1.pkl','wb'))
