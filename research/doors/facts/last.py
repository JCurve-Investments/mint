import sys; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from worth import *; from pool import sister; from scipy.stats import norm; print('=====')
B=pd.read_csv(ME+'books_daily.csv',index_col=0,parse_dates=True)
def hold(k): c=Y(k).close; r=np.log(c).diff(); return (c.shift(-1)/c-1)*(.10/(r.rolling(60,min_periods=40).std()*252**.5)).clip(upper=1.5).shift(1)
H=dict(f5_gold=hold('GLD'),f4=hold('GLD'),f5_sister=pd.concat([hold(k) for k in('SLV','PPLT','PALL')],axis=1).mean(axis=1))
for n in B:
    q=pd.concat([B[n],H[n]],axis=1,sort=True).dropna(); q.columns=['x','h']; k=q.index.year*4+q.index.quarter; u=np.unique(k); J=[np.flatnonzero(k==z) for z in u]; R=np.random.default_rng(1)
    def f(a): b=np.polyfit(a[:,1],a[:,0],1); e=a[:,0]-b[0]*a[:,1]; return e.mean()/e.std()*252**.5
    v=f(q.values); e=np.std([f(q.values[np.concatenate([J[i] for i in R.integers(0,len(u),len(u))])]) for _ in range(600)]); print(n,'holding tilt',round(np.polyfit(q.h,q.x,1)[0],2),'reward without it %+.2f (%.2f)'%(v,e))
    for a,b in((None,'2015-12-31'),('2016-01-01',None)): print('    ',a or '',b or '',round(f(q[a:b].values),2))
F=[]
for k,m in(('SLV','SI'),('PPLT','PL'),('PALL','PA')): q=sister(k,m); F.append(frame(q.mean(axis=1).where(q.notna().sum(axis=1)>=4),Y(k).close,a='2006-01-01'))
A=pd.concat([f.add_suffix(str(i)) for i,f in enumerate(F)],axis=1,sort=True); R=np.random.default_rng(5); st=lambda A:np.mean([rc(*A[['u%d'%i,'y%d'%i]].dropna().values.T) for i in range(3)]); uc=['u0','u1','u2']; o=[]
for _ in range(300): B2=A.copy(); B2[uc]=np.roll(A[uc].values,int(R.integers(120,len(A)-120)),0); o.append(st(B2))
print('sister pool',round(st(A),3),'shifted spread',np.std(o).round(3),'as large',np.mean(np.abs(o)>=st(A)))
t=dict(F1=.051/.032,F2=.034/.021,F3=.018/.022,F4=.076/.034,F5=.076/.029,F6=.014/.042,F7=.006/.224,S1=.016/.027,S2=-.027/.016); p={k:2*norm.sf(abs(v)) for k,v in t.items()}; s=sorted(p,key=p.get); h=0
for i,k in enumerate(s): h=max(h,min(1,(9-i)*p[k])); print(k,'p %.3f Holm %.2f'%(p[k],h))
