"""X2 on MINT's own orders with the real bookkeeping, and R as a book. python3 final.py dev|exam"""
import sys; PH=sys.argv[1]; sys.argv=['h2.py','none']; from h2 import *; import pickle
@njit(cache=True)
def orders(p,w,v,ir,k,yr,a,b,edge):
    """the engine ledger's own order list: signed size traded at each bar (copy of spec.ledger's rule)"""
    n=len(w); q=np.zeros(n); h=0.
    for i in range(n):
        x=0.
        if abs(w[i]-h)>edge or (w[i]==0 and h!=0): q[i]=w[i]-h; x=-abs(w[i]-h)*(a+b*v[i]); h=w[i]
        r=p[i+1]/p[i]-1; o=x+h*r+(1-abs(h))*ir[i//k]/(yr*k); g=1+o; h=h*(1+r)/g if g>.05 else 0.
    return q
def X(F,s,a,b):
    f=F[s]; t=f['t'].values.astype('datetime64[ns]')
    if s=='btc': r,_,ir,ix,Q=btcset('oracle'); w=Q[0]; V,p=Q[3],Q[4]; st=pd.DatetimeIndex(ix[0]+np.arange(len(w))*pd.Timedelta('6h')); k,yr=4,365.
    else: r,_,ir,ix,Q=goldset(s,'oracle'); w=Q[4]; p=Q[0]; V=np.nan_to_num(Q[2][:-1],nan=.01); st=pd.DatetimeIndex((ix[:len(w)]+pd.Timedelta('16h')).tz_localize(NY).tz_convert('UTC').tz_localize(None)); k,yr=1,252.
    a_,b_=S0.FEE['btc' if k==4 else 'gold']; q=orders(p,w,V,ir*yr,k,yr,a_,b_,.02); st=np.asarray(st,dtype='datetime64[ns]'); T_=lambda x:np.datetime64(T(x),'ns'); m=(q!=0)&(st>=T_(a))&(st<T_(b)); i=np.searchsorted(t,st[m]); ok=i<len(t); i=np.minimum(i,len(t)-1); ok&=(t[i]-st[m])<=np.timedelta64(4,'h'); i=i[ok]; qq=q[m][ok]; d=((st[m][ok]-np.datetime64(ix[0],'ns'))//np.timedelta64(1,'D')) if k==4 else np.flatnonzero(m)[ok]; sc=(ix>=T(a))&(ix<T(b)); Y_=sc.sum()/yr
    print(f'\n== {s} {a} to {b}: {len(qq)} orders, turnover {np.abs(qq).sum()/Y_:.1f} a year')
    def book(fill,lab):
        g=qq*(f['p5'][i]-f['p5'][fill]); le=r.copy(); np.add.at(le,d.astype(int),g); S=score(r,le,ir,ix,T(a),T(b),yr); e=er(S['x'],S['ix'],'M',yr); h=pd.Series(S['x'],S['ix']); print(f"{lab:34s} gain {e[0]:+.3f} ({e[1]:.3f}) points, {1e4*g.sum()/np.abs(qq).sum():+.1f} bp a unit, buys {1e4*g[qq>0].sum()/np.abs(qq[qq>0]).sum():+.1f} sells {1e4*g[qq<0].sum()/np.abs(qq[qq<0]).sum():+.1f}, waited {(fill>i).mean():.2f}, mean {(t[fill]-t[i]).mean()/np.timedelta64(1,'h'):.1f} h, low {S['low']:.4f}, fall ratio {S['fall']:.3f}",'by year',(h.groupby(h.index.year).sum()*100).round(2).to_dict())
    for pr in(1,0): o,_=forecast(F,s,pr); eb,es=waits(f,o,s); book(np.where(qq>0,eb[i],es[i]),'X2, learnt, others as prior' if pr else 'X1, learnt alone')
    for c in(1,2,4,8,24): j=np.minimum(i+c,len(t)-1); book(np.where((t[j]-t[i])<=np.timedelta64(30,'h'),j,i),f'no learning: always {c} hours later')
def R(a,b,names,D,lab,K=.314):
    """book of markets, weight by learnt trust against equal weight; K from Yahoo others to 2009"""
    Z=pd.DataFrame({m:x.groupby(x.index.year).mean()/x.groupby(x.index.year).std()*252**.5 for m,x in D.items() if m in names}); past=Z.expanding().mean().shift(1).where(Z.notna().cumsum().shift(1)>=3); mu=.35
    W=((mu+K*(past-mu))/mu).clip(.5,1.5).fillna(1.); E=pd.DataFrame({m:D[m]/D[m].std() for m in Z}).loc[a:b]; w=W.reindex(E.index.year).values; on=E.notna(); E0=(E.fillna(0)).sum(axis=1)/on.sum(axis=1).clip(lower=1); wv=pd.DataFrame(w,E.index,E.columns).where(on,0); E1=(E.fillna(0)*wv).sum(axis=1)/wv.sum(axis=1).clip(lower=1e-9); x=E1*E0.std()/E1.std()-E0; sc=.10/(E0.std()*252**.5); e=er((x*sc).values,E.index,'M',252); print(f'R {lab} {a} to {b}: markets {E.shape[1]}, gain at 10% swing {e[0]:+.2f} ({e[1]:.2f}), equal book ratio {E0.mean()/E0.std()*252**.5:.2f}')
if __name__=='__main__':
    F=pickle.load(open('/tmp/c2learn/fits.pkl','rb')); ab=(('btc','2018-03-01','2022'),('xauusd','2009-10-01','2017')) if PH=='dev' else (('btc','2022','2025-07-01'),('xauusd','2017','2025-03-21'))
    for s,a,b in ab: X(F,s,a,b)
    YA=pickle.load(open('/tmp/six_learner.pkl','rb')); D={m:(x.F-x.C).replace([np.inf,-np.inf],np.nan).dropna() for m,x in YA[3].items() if YA[4][m]!='share'}
    R(*(('1990','2009') if PH=='dev' else ('2010','2025')),list(D),D,'Yahoo others'); G={}
    for s in ALL:
        r,_,ir,ix,_=goldset(s,'none2') if False else goldset(s,'oracle'); G[s]=pd.Series(r-ir,ix).loc['2009-10':].replace(0,np.nan).fillna(0)
    R(*(('2013','2016') if PH=='dev' else ('2017','2025-03-21')),ALL,G,'28 minute markets')
