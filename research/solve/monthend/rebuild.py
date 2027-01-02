from lib import *
P=gsw(); R={}
for T in(2,3,5,7,10,20,30): R[f'A{T}']=parbond(fred(f'DGS{T}'),T)
LO={2:'1961-06-14',5:'1961-06-14',7:'1961-06-14',10:'1971-08-16',20:'1981-07-02',30:'1985-11-25'}
for T,lo in LO.items(): R[f'B{T}']=gswbond(P,T,lo)[0]
for t in('TLT','IEF','IEI','SHY','VUSTX','VFITX'): R[t]=yahoo(t).adj.pct_change()
E_={k:(r-bill(r.index)) for k,r in R.items()}; X=pd.DataFrame(E_); X.to_pickle('/tmp/me_dl/excess.pkl')
print('links of daily returns'); print(X[['A10','B10','IEF','VFITX']]['2003':].corr().round(3).to_string()); print(X[['A30','B30','A20','B20','TLT','VUSTX']]['2007':].corr().round(3).to_string()); print('1986-2002 link A30 B30 A20 B20 VUSTX',X[['A30','B30','B20','VUSTX','A10','B10']]['1986':'2001'].corr().round(3).to_string())
print('yearly mean, swing 1990-2001',(X['1990':'2001'].mean()*252*100).round(1).to_dict()); print('2007-2024',(X['2007':'2024'].mean()*252*100).round(1).to_dict())
PER=[('1962','1975-12'),('1976','1985-12'),('1986','2002-07'),('2002-08','2025-06'),('2015','2025-06'),('2019-10','2025-06')]
def main(src):
    a=X[src+'10']; l=X[src+'30'].combine_first(X[src+'20']); return pd.DataFrame(dict(a=a,l=l))
def combo(src,lag=0,w=3,cost=0.):
    Z=main(src); o=[]
    for c in Z: x=Z[c].dropna(); v=vol(x); o.append(months((x*(.10/v)).dropna(),lag,w)-cost*2*(.10/v).groupby(v.index.to_period('M')).last())
    return pd.concat(o,axis=1).mean(axis=1)
for s in 'AB':
    print('\nMAIN source',s,'10 and 30 year, equal risk; reward (error) gross | net .02% a side | % a month of a 10% engine | months above zero')
    g,n=combo(s),combo(s,cost=.0002)
    for a,b in PER:
        q=g[a:b]
        if len(q)<30: continue
        r,e=reward(q); rn,_=reward(n[a:b]); print(f'  {a}-{b}: n {len(q)} {r:+.2f} ({e:.2f}) | {rn:+.2f} | {100*q.mean():+.3f} | {100*(q>0).mean():.0f}%')
pd.DataFrame(dict(A=combo('A'),B=combo('B'))).to_csv(H+'monthly_rebuild.csv')
print('\neach series: reward (error) gross'); rows={}
for k in X:
    rows[k]={f'{a}-{b}':('%+.2f (%.2f)'%reward(months(X[k])[a:b],1000) if len(months(X[k])[a:b])>48 and (len(months(X[k])[a:b])>.9*len(pd.period_range(a,b,freq='M'))) else '') for a,b in PER}
print(pd.DataFrame(rows).T.to_string())
print('\nplacebo windows, 3 sessions ending lag sessions earlier, source B'); 
for a,b in PER: print(' ',a,b,[round(reward(combo('B',lag=l)[a:b],10)[0],2) if len(combo('B')[a:b])>30 else None for l in(0,1,2,3,4,5,6,8,10,12)])
print('\nall other sessions, yearly % excess (B10,B30) against the three'); 
for a,b in PER[2:]:
    for k in('B10','B30'): x=X[k][a:b].dropna(); p=pos(x.index); print(' ',a,b,k,'three: %.2f  rest: %.2f'%(100*x[p<3].sum()/len(x)*252,100*x[p>=3].sum()/len(x)*252))
