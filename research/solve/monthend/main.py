from lib import *
X=pd.read_pickle('/tmp/me_dl/excess.pkl'); Z=pd.read_csv(H+'dose.csv',index_col=0); Z.index=pd.PeriodIndex(Z.index,freq='M'); Z=Z['1986':'2025-06']
def comb(lag=0,w=3,cols=('B10','B30')):
    o=[]
    for c in cols: x=X[c].dropna(); o.append(months((x*(.10/vol(x))).dropna(),lag,w))
    return pd.concat(o,axis=1).mean(axis=1)
def ols(y,V):
    A=np.c_[np.ones(len(y)),V]; return np.linalg.lstsq(A,y,rcond=None)[0]
def reg(y,V,B=4000,seed=3):
    d=pd.concat([y.rename('y'),V],axis=1).dropna(); g=[q.values for _,q in d.groupby(d.index.year)]; b=ols(d.y.values,d.values[:,1:]); r=np.random.default_rng(seed); o=[]
    for _ in range(B): q=np.concatenate([g[i] for i in r.integers(0,len(g),len(g))]); o.append(ols(q[:,0],q[:,1:]))
    return b,np.std(o,0),len(d)
if __name__=='__main__':
    y=comb()*100; D=Z[['dose']]*10   # percent a month at 10% swing, per .1 year of lengthening
    b,e,n=reg(y,D); print(f'MAIN: n {n}; slope {b[1]:+.3f} ({e[1]:.3f}) % per .1 year, t {b[1]/e[1]:.2f}; intercept {b[0]:+.3f} ({e[0]:.3f}); mean pay {y["1986":].mean():.3f}; share explained {b[1]*D.dose.mean()/y["1986":].mean():.2f}')
    for l in(5,8,11): b,e,n=reg(comb(l)*100,D); print(f'  control window {l} earlier: slope {b[1]:+.3f} ({e[1]:.3f})')
    for a,c in(('1986','2002-07'),('2002-08','2025-06'),('2015','2025-06')): b,e,n=reg(y[a:c],D[a:c]); print(f'  {a}-{c}: slope {b[1]:+.3f} ({e[1]:.3f}), intercept {b[0]:+.3f} ({e[0]:.3f})')
    mu=D.groupby(D.index.year).transform('mean'); b,e,n=reg(y,pd.DataFrame(dict(within=(D-mu).dose,between=mu.dose))); print('  within / between years',b.round(3),e.round(3))
    f=pd.Series(Z.index.month%3==2,Z.index); 
    for nm,k in(('refunding',f),('others',~f)):
        q=y.reindex(Z.index)[k]; r=reward(q); print(f'  {nm}: mean {q.mean():.3f}% n {len(q)} reward per month kept {q.mean()/q.std()*12**.5:.2f} ; 1986-2002 {q[:"2002-07"].mean():.3f} 2002-25 {q["2002-08":].mean():.3f} 2015- {q["2015":].mean():.3f}')
    b,e,n=reg(y,f.astype(float).to_frame('f')); print('  refunding minus others %.3f (%.3f)'%(b[1],e[1]))
    V=pd.DataFrame(dict(dose=Z.dose*10,relief=Z.relief*100)); b,e,n=reg(y,V); print('  dose and auction relief (per 1% of index length) together',b.round(3),e.round(3))
    V=pd.DataFrame(dict(newlong=Z.newlong*100,newlen=Z.newlen*100)); b,e,n=reg(y,V[['newlen']]); print('  new length alone per 1%',b.round(3),e.round(3))
    print('by maturity: mean % in three sessions, slope on dose')
    for c in('B2','B5','B7','B10','B20','B30'):
        b,e,n=reg(months(X[c])['1986':]*100,D); print(f'  {c}: mean {months(X[c])["1986":].mean()*100:.3f}; slope {b[1]:+.3f} ({e[1]:.3f}); intercept {b[0]:+.3f} ({e[0]:.3f})')
    print('each session, % of 10% engine, B; sessions before end 9..0 then after 1..10; mean | refunding minus other')
    for a,c in(('1986','2002-07'),('2002-08','2025-06')):
        o=[];o2=[]
        x=sum((X[k]*(.10/vol(X[k].dropna()))) for k in('B10','B30')).dropna()/2; p=pos(x.index); m=x.index.to_period('M'); first=pd.Series(1,x.index).groupby(m).cumcount()
        for j in range(9,-1,-1): q=x[p==j]; q.index=q.index.to_period('M'); q=q[a:c]; o.append(100*q.mean()); k=q.index.month%3==2; o2.append(100*(q[k].mean()-q[~k].mean()))
        for j in range(10): q=x[first==j]; q.index=q.index.to_period('M')-1; q=q[a:c]; o.append(100*q.mean()); k=q.index.month%3==2; o2.append(100*(q[k].mean()-q[~k].mean()))
        print(' ',a,np.round(o,3).tolist(),'err ~%.3f'%(100*q.std()/len(q)**.5)); print('      ',np.round(o2,3).tolist())
