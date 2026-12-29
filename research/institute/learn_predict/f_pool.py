"""trend rule on all markets: how many independent witnesses, how strong, how tied to E1"""
from e_trend import *
mk=load(); M=world(); r,l,e,c=base(M); D={}
for m,(k,s) in mk.items():
    p=s.values; n=len(p); a=np.r_[0,p[1:]/p[:-1]-1]; v=np.sqrt(ew(a*a,20)); Z=np.array([np.r_[np.zeros(L),p[L:]/p[:-L]-1]>0 for L in L5]).mean(0) if n>300 else None
    if Z is None: continue
    w=np.minimum(.10/np.maximum(v*252**.5,1e-4),4.); f=np.r_[0,(Z*w)[:-1]]*a; b=np.r_[0,w[:-1]]*a; D[m]=(pd.Series(f[250:],s.index[250:]),pd.Series(b[250:],s.index[250:]))
W=pd.DataFrame({m:x[0] for m,x in D.items()}).resample('W-FRI').sum(min_count=1); B=pd.DataFrame({m:x[1] for m,x in D.items()}).resample('W-FRI').sum(min_count=1)
G={}
for m in W: 
    b=B[m].dropna(); f=W[m].dropna(); beta=f.expanding(100).cov(b)/b.expanding(100).var(); G[m]=f-beta.shift(1)*b       # timing only: less what a steady holding earns
G=pd.DataFrame(G); e1=pd.Series((r-M.ir),RD).resample('W-FRI').sum(); e1=e1[e1.index>='2015-10-05']; O=[]
kind={m:mk[m][0] for m in W}; J_=dict(allm=list(W),notshare=[m for m in W if kind[m]!='share'],coins=[m for m in W if kind[m]=='coin'])
for src,A in(('long trend',W),('timing only',G)):
    for nm,S in J_.items():
        for a in('1990','2005','2015-10'):
            X_=A.loc[a:,S]; X_=X_.loc[:,X_.count()>.6*len(X_)] if nm!='coins' else X_
            if X_.shape[1]<5: continue
            N=X_.shape[1]; C=X_.corr(min_periods=100).values; iu=np.triu_indices(N,1); rho=np.nanmean(C[iu]); sd=X_.std(); pool=(X_/sd).mean(axis=1).dropna(); s1=(X_.mean()/sd*52**.5).mean(); sp=pool.mean()/pool.std()*52**.5; C0_=np.nan_to_num(C); ev=np.linalg.eigvalsh(C0_); pr=ev.sum()**2/(ev**2).sum(); j=pd.concat([pool,e1],axis=1).dropna(); O.append(dict(rule=src,pool=nm,since=a,N=N,rho=rho,Neff=N/(1+(N-1)*rho),Neff_eig=pr,one=s1,pool_S=sp,pool_err=1/(len(pool)/52)**.5,link_E1=j.corr().iloc[0,1]))
O=pd.DataFrame(O); pd.set_option('display.width',220,'display.max_columns',30); print(O.round(3).to_string()); O.round(4).to_csv('out/pool.csv',index=False)
sd=G.std(); pool=(G/sd).mean(axis=1); q=pool.groupby(pool.index.year//5*5).agg(lambda x:x.mean()/x.std()*52**.5); print('timing-only pool by five years',q.round(2).to_dict()); pool=(W/W.std()).mean(axis=1); q=pool.groupby(pool.index.year//5*5).agg(lambda x:x.mean()/x.std()*52**.5); print('long trend pool by five years',q.round(2).to_dict())
q=pd.concat([(G/sd).mean(axis=1),e1],axis=1).dropna(); y=q.groupby(q.index.year).sum(); print('yearly link pool and E1',y.corr().iloc[0,1],len(y))
x=(r-M.ir)[ON['2015-10-01']]; print('E1 ratio',x.mean()/x.std()*365**.5,'swing',x.std()*365**.5,'skew',pd.Series(x).skew(),'kurt',pd.Series(x).kurt(),'autocorr monthly',pd.Series(np.add.reduceat(x,np.arange(0,len(x),30))).autocorr())
