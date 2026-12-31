"""Floor again: mean and lower tail of the result, with .1% cost on each change of size (weekly look), and the real past in its own order."""
src=open('floor.py').read().split('def draw')[0]; exec(src)
r=e[((g.integers(0,n,(N,T//60+1))[:,:,None]+np.arange(60))%n).reshape(N,-1)[:,:T]]-e.mean()+.85*sd/365**.5
def path(R,size,every=7):
    M=len(R); E=np.ones(M); H=np.ones(M); f=np.zeros(M); s=size(E,H)*np.ones(M); 
    for t in range(R.shape[1]):
        if t%every==0: q=size(E,H)*np.ones(M); E=E*(1-.001*abs(q-s)); s=q
        E=E*(1+tb+s*R[:,t]); H=np.maximum(H,E); f=np.maximum(f,1-E/H)
    return E,f
yrs=5.5; S=lambda E,f:np.array([100*(np.median(E)**(1/yrs)-1),100*(E.mean()**(1/yrs)-1),100*(np.quantile(E,.05)**(1/yrs)-1),100*np.median(f),100*np.quantile(f,.95)])
K=np.arange(.1,1.01,.1); Z=np.array([S(*path(r,lambda E,H,k=k:k)) for k in K])
for fl,m in((.10,5.5),(.15,4),(.20,4)):
    F=lambda E,H:np.clip(m*(E/H-(1-fl))/(E/H),0,1); z=S(*path(r,F)); a=[z[j]-np.interp(z[3],Z[:,3],Z[:,j]) for j in range(3)]; b=[z[j]-np.interp(z[4],Z[:,4],Z[:,j]) for j in range(3)]; print(fl,m,'median, mean, 1-in-20 return, typical fall, 1-in-20 fall',z.round(1),'gain at same typical fall (median, mean, poor case)',np.round(a,1),'at same 1-in-20 fall',np.round(b,1))
    for s0 in('2015-10','2020-01'):
        y=(x-B.tb)[s0:'2025-06-26'].values[None]; L=y.shape[1]/365; tb0=tb; E,f=path(y,F); q=[(lambda E,f:(100*(E[0]**(1/L)-1),100*f[0]))(*path(y,lambda E,H,k=k:k)) for k in np.arange(.1,1.01,.05)]; ret=100*(E[0]**(1/L)-1); print('   real past',s0,'%.1f / %.1f'%(ret,100*f[0]),'constant size at the same fall %.1f'%np.interp(100*f[0],[u[1] for u in q],[u[0] for u in q]))
