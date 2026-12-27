"""Used-up past to June 2025, version 6's Bitcoin book: harm check only"""
from two import *
ge=R6[0]-R6[1]*R6[2]; on=R6[1]>0; hv=RF<=.75; rng=np.random.default_rng(2); K=len(ge)//90; S=[(rng.integers(0,K,K)[:,None]*90+np.arange(90)).ravel() for _ in range(2000)]; O=rules(R1,R6,RF,('P1','today','D','P1f','L1','L1D','L2','P1w')); X={k:lay(R6,v[0]) for k,v in O.items()}; out=[]
e=lambda x,i=slice(None):100*Y*((ge+x)[i].mean()/(ge+x)[i].std()-ge[i].mean()/ge[i].std())*ge[i].std()
fall=lambda r:100*(1-np.cumprod(1+r)/np.maximum.accumulate(np.cumprod(1+r))).max()
for k,(m,F,ev) in O.items():
    x=X[k]; cu=(m<1)&on; q=lambda f:np.std([f(i) for i in S]); j=slice(int(np.argmax(RD>='2020-01-01')),None)
    out.append(dict(rule=k,gain=e(x),err=q(lambda i:e(x,i)),since2020=e(x,j),less_P1=e(x)-e(X['P1']),less_err=q(lambda i:e(x,i)-e(X['P1'],i)),cut_days=cu.sum(),overlap=hv[cu].mean() if cu.any() else np.nan,least=(m*RF)[on].min(),fall=fall(R6[0]+x),fall_book=fall(R6[0]),proven=sum(z[2]==3 for z in ev),jump=np.nan))
for d,(nm,kw,rr) in zip([o for o in out if o['rule'] in('P1','D')],[('P1',{},R1),('D',dict(dl=1),R1)]): d['jump']=100*np.abs(np.diff(soft2.run(rr,**P1,**kw)[4],axis=0)).max()
D=pd.DataFrame(out); pd.set_option('display.width',220); print(D.round(2).to_string()); D.round(3).to_csv(H2+'/out/past.csv',index=False)
G=jl0.arr([z for z in jl0.reals()['gold'] if z['date']<='2025-06-30']); g0=G[0]-G[1]*G[2]
for nm,kw in (('P1',{}),('D',dict(dl=1))): q=soft2.run(G,252,**P1,**kw); x=q[0]; print('gold',nm,'gain',round(100*252*((g0+x).mean()/(g0+x).std()-g0.mean()/g0.std())*g0.std(),2),'largest jump',round(100*np.abs(np.diff(q[4],axis=0)).max(),1),'cut days',int(((q[1]<1)&(G[1]>0)).sum()))
