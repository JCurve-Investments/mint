from sim import *
# company amounts, in shares of the account, average, from the published words (REPORT 1, SPEC_V2, safe report): (yearly chance, share lost)
CO={'MINT original':[(.01,.50),(.001,.22),(.001,.2)],'MINT refined':[(.01,.084)]*2+[(.005,.07)]*2+[(.001,.11)]*2+[(.001,.2)],
'CORE original':[(.01,.10),(.005,.21),(.005,.10),(.001,.25),(.001,.13),(.001,.2)],'CORE refined':[(.01,.05)]*2+[(.005,.10)]*2+[(.001,.25)]+[(.001,.07)]*2+[(.001,.2)],
'GROWTH original':[(.01,.55),(.001,.2),(.001,.2)],'GROWTH refined':[(.01,.084)]*3+[(.005,.06)]*2+[(.001,.10)]*2+[(.001,.2)],'Full trend + crash':[(.01,.09)]*3+[(.005,.07)]*2+[(.001,.11)]*2+[(.001,.2)],'60% refined MINT+200':[(.01,.05)]*2+[(.005,.04)]*2+[(.001,.07)]*2+[(.001,.3)]}
X=load(); fails=[True]
def hook(rng,x,k,c,ix,lam,X):
    if not fails[0]: return x
    x=x.copy(); n=x.shape[1]
    for p,s in CO[k]: d=np.ceil(rng.exponential(365/p,len(x))).astype(int); j=np.flatnonzero(d<n); x[j,d[j]]=(1+x[j,d[j]])*(1-s)-1
    return x
O={}
for nm in('no failures','companies may fail'):
    fails[0]=nm!='no failures'; R=many(X,{k:CAND[k] for k in CO},B=20000,n=(1825,),seed=5,hook=hook)
    for k,o in R.items(): r,d=o[1825].T; O[k+' | '+nm]=dict(ret=np.median(r),lo=np.quantile(r,.05),hi=np.quantile(r,.95),fall=np.median(d),bad=np.quantile(d,.95),c30_1=100*((r>=30)&(d<=1)).mean(),c20_10=100*((r>=20)&(d<=10)).mean(),c15_10=100*((r>=15)&(d<=10)).mean(),c10_5=100*((r>=10)&(d<=5)).mean(),c30=100*(r>=30).mean(),loss=100*(r<0).mean(),f30=100*(d>30).mean())
O=pd.DataFrame(O).T.round(2); print(O.to_string()); O.to_csv(OUT+'blind_5y.csv'); p=pd.read_csv(REP+'refine/final/out/monte_carlo_5y.csv'); print(p[p.case.isin(['no failures','companies may fail'])].to_string())
