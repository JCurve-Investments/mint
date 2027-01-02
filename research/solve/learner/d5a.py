"""development of the repair: does the frozen target of size by swing age? Twin: target fixed for ever from the first 3 years. Learner: keeps learning the market's normal swing"""
from score import *
def targets(M,y0=3):
    v=pd.Series(np.fmax(M['v']*M['ppy']**.5,1e-4)); n0=int(M['ppy']*y0); a=.7*v.iloc[60:n0].median(); O={}
    O['expanding']=.7*v.expanding(60).median(); 
    for y in(1,2,3,5): O[f'last {y}y']=.7*v.rolling(int(y*M['ppy']),min_periods=60).median()
    return a,{k:z.values for k,z in O.items()},n0
if __name__=='__main__':
    D=dev(); R={}; DR={}
    for y0 in(1,3):
        for m,M in D.items():
            M=prep(M); a,T,n0=targets(M,y0); n=len(M['p'])
            if n<n0+M['ppy']*1.5: continue
            M['s0']=n0; vy=np.fmax(M['v']*M['ppy']**.5,1e-4); w=lambda t:np.minimum(t/vy,1.); M['u']=M['u']*M['tg']/a; M['cs']=M['cs']*M['tg']/a; M['u']=np.nan_to_num(M['u']); M['cs']=np.nan_to_num(M['cs']); y=years(M)
            # money in plain returns, not in target units: u = ex/a
            for f in 'BG':
                H0=hold(M,f,w(a)); DR.setdefault((y0,M['kind']),[]).append(np.nanmean(w(a)[n0:]>=.99))
                for k,t in T.items(): R.setdefault((y0,k,f),[]).append((M['kind'],y,compare(M,hold(M,f,w(t)),H0)))
                R.setdefault((y0,'no size by swing',f),[]).append((M['kind'],y,compare(M,hold(M,f,np.where(np.isfinite(M['v']),.7,np.nan)),H0)))
        print('share of days the frozen target gives full size',{k:round(float(np.mean(v)),2) for k,v in DR.items() if k[0]==y0})
        for (q,k,f),r in R.items():
            if q!=y0: continue
            g=pool(r,'n',FAM); iv=pool(r,'n',FAM,'iv'); d=pool(r,'d',FAM); print(f"start {y0}y {k:16s} {f} net {g[0]:+.3f} ({g[1]:.3f}) double {d[0]:+.3f} inv.var {iv[0]:+.3f} ({iv[1]:.3f}) | "+' '.join(f"{z} {x[0]:+.3f}({x[1]:.3f})" for z,x in g[2].items())+' fall '+' '.join(f"{np.mean([x[2]['fall'][0]/x[2]['fall'][1] for x in r if x[0]==z and x[2] and x[2]['fall'][1]>0]):.3f}" for z in FAM))
