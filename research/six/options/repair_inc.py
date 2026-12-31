from trend import *; from income import f
def go(X,on,sp,H=30,a=1.,b=2.,L=91):
    n=len(X); S=X.close.values; P=np.zeros(n); end=np.full(n,np.nan); T=H/365; c1=[X[k].values for k in('a30','c30','p30')]
    for i in np.flatnonzero(on[:n-H]):
        if X.index[i+H]-X.index[i]>pd.Timedelta(days=H+3): continue
        A,C,Pp=(z[i] for z in c1); w=A*T**.5; F=1+X.carry.values[i]*T; c=0.; Ks=[]
        for z,cp,q in((-a,'P',1),(-b,'P',-1),(a,'C',1),(b,'C',-1)): K=F*np.exp(z*w); v=smile(A,C,Pp,np.log(K),T,T); p=bs(F,K,v,T,cp); c+=q*p-min(sp*vega(F,K,v,T)+min(.0003,.125*p),p if q>0 else 9); Ks.append(K)
        s=S[i+H]/S[i]; pay=max(Ks[0]-s,0)-max(Ks[1]-s,0)+max(s-Ks[2],0)-max(s-Ks[3],0); wid=max(Ks[0]-Ks[1],Ks[3]-Ks[2]); end[i]=(c-pay)/(wid-c); P[i+H]+=end[i]
    x=P*.02/H; m=n//L; bb=x[-m*L:].reshape(m,L).mean(1); return pd.Series(x,X.index),pd.Series(end,X.index),(36500*x.mean(),36500*bb.std(ddof=1)/m**.5)
if __name__=='__main__':
    X=surface('btc'); out=(X.u.shift(1).fillna(1)<.05).values; c=np.log(X.close); sd=c.diff().rolling(60).std(); side=((c-c.shift(60)).abs()<.5*sd*60**.5).shift(1).fillna(False).astype(bool).values
    print('out of the market %.2f of days'%out.mean())
    for nm,on in(('MAIN engine out',out),('engine in',~out),('always',out|True),('out or sideways',out|side),('hindsight sideways',base('btc').sideways.reindex(X.index).fillna(0).astype(bool).values)):
        for sp in((.005,.0,.02) if nm.startswith('MAIN') else (.005,)): x,e,q=go(X,on,sp); print(nm,'cost',sp,'points a year at 2%% cap %s; mean part %.3f of its risk, won %.2f; 2018-22 %.2f, 2023 on %.2f; worst month %.2f, fall %.2f'%(f(q),e.mean(),(e.dropna()>0).mean(),36500*x[:'2022'].mean(),36500*x['2023':].mean(),100*x.resample('ME').sum().min(),100*(x.cumsum().cummax()-x.cumsum()).max()),'by year',(100*x.groupby(x.index.year).sum()).round(2).tolist() if sp==.005 else ''); 
        if nm.startswith('MAIN'): m=base('btc').e1.resample('ME').sum(); print('  link by month with the half',round(x.resample('ME').sum().corr(m),2)) 
    x,e,q=go(X,out,.005); w=pd.Series(out,X.index); iv=X.a30; rv=np.sqrt((np.log(X.close).diff()**2)[::-1].rolling(30).mean()[::-1].shift(-1)*365); print('implied minus later by year, engine out',(100*(iv-rv))[w].groupby(X.index[w].year).mean().round(1).to_dict())
