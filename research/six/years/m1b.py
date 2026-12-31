from sim import *
X=load();R=[]
for n,k in {'main':{},'30-day blocks':dict(B=30),'365-day blocks':dict(B=365),'lower income from winning days':dict(win=True),'second draw':dict(seed=2),'level error 0':dict(sd=1e-6),'level error 4.6':dict(sd=4.6)}.items():
    W=World(X,N=10000,**k); s=stats(W.run()); a=show(s); R.append(dict(check=n,**a,corr=np.corrcoef(s['y'][:,:-1].ravel(),s['y'][:,1:].ravel())[0,1]))
for n,k in {'Bitcoin crash only':dict(crashes=True),'company failure only':dict(fails=True)}.items(): W=World(X,N=10000);R.append(dict(check=n,**show(stats(W.run(**k)))))
D=pd.DataFrame(R).round(2);D.to_csv('out_checks.csv',index=False);print(D.to_string())
