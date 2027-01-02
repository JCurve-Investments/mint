from main import *
CL=dict(companies=('VWESX','VFSTX','VFICX','VCLT'),mortgages=('VFIIX','FGMNX','VMBS'),towns=('VWITX','VWLTX','VWAHX','VMLTX'),inflation=('VIPSX','LTPZ','SCHP')); ETF={'VCLT','VMBS','LTPZ','SCHP'}
def fund(t):
    y=yahoo(t); 
    if t in ETF: r=y.adj.pct_change(); return r-bill(r.index)
    c=y.close; d=y['div']; r=c.pct_change(); u=d[d>0]/c[d>0]; 
    if not len(u): raise SystemExit('no payouts '+t)
    usual=u.rolling(12,min_periods=3,center=True).median(); lump=u[u>3*usual]; reg_=u[~u.index.isin(lump.index)]
    yr=(reg_.rolling('365D').sum()).reindex(c.index).ffill(); yr=yr.where(c.index>=reg_.index[0]+pd.Timedelta(days=360)).bfill(limit=400)
    g=pd.Series(c.index,c.index).diff().dt.days; r=r+yr*g/365+lump.reindex(c.index).fillna(0); return r-bill(r.index)
T=X[['A5','A30']].copy(); T['L']=X.A30.combine_first(X.A20).combine_first(X.B20); T=T[['A5','L']].dropna()
def own(r):
    d=pd.concat([r.rename('r'),T,T.shift(1).add_suffix('1')],axis=1).dropna(); A=np.c_[np.ones(len(d)),d.iloc[:,1:].values]; y=d.r.values; n=len(d); XX=np.einsum('ti,tj->tij',A,A); Xy=A*y[:,None]; cx=np.cumsum(XX,0); cy=np.cumsum(Xy,0); o=np.full(n,np.nan)
    for i in range(252,n): b=np.linalg.solve(cx[i-2]-(cx[i-252]),cy[i-2]-cy[i-252]); o[i]=y[i]-A[i,1:]@b[1:]
    return pd.Series(o,d.index).dropna()
def scaled(x,lag): x=x[x.abs()<.06]; return months((x*(.10/vol(x))).clip(-.2,.2).dropna(),lag,3)
if __name__=='__main__':
    R={}; bad={}
    for c,L in CL.items():
        for t in L:
            r=fund(t); o=own(r); k=o.abs()>.025; bad[t]=[str(x.date()) for x in o.index[k]][:8]; R[t]=(r,o.where(~k))
    print('own-part days over 2.5% left out',bad)
    for lag in(0,5,8,11):
        cl=pd.DataFrame({c:pd.DataFrame({t:scaled(R[t][1].dropna(),lag) for t in L}).mean(axis=1) for c,L in CL.items()}); a=cl.mean(axis=1)['1986':]
        if lag==0: A0=a; cl0=cl
        print('OWN PART, lag',lag,'all %.2f (%.2f) n %d, %% a month %.3f'%(*reward(a),len(a),100*a.mean()),{c:'%.2f (%.2f)'%reward(cl[c].dropna(),1000) for c in cl},'since 2002-08 %.2f (%.2f)'%reward(a['2002-08':],1000))
    print('each fund: raw reward in the window | own part | link with Treasury rule'); g=comb()
    for t,(r,o) in R.items(): m=months(r.dropna()); print(f'  {t}: from {str(m.index[0])} raw %.2f (%.2f)'%reward(m,500),'own %.2f (%.2f)'%reward(scaled(o.dropna(),0),500),'link %.2f'%m.corr(g))
    for s in('DAAA','DBAA'):
        y=fred(s).dropna()['1985':]; r=parbond(y,25); r=r-bill(r.index); o=own(r); print('Moody',s,'raw %.2f (%.2f)'%reward(months(r.dropna())['1986':]),'own %.2f (%.2f)'%reward(scaled(o,0)),'controls',[round(reward(scaled(o,l),50)[0],2) for l in(5,8,11)])
    b,e,n=reg(A0*100,Z[['dose']]*10); print('own part on Treasury dose',b.round(3),e.round(3))
    print('\nnight and day, funds 2002-25, % in each of the last three sessions: night | day')
    for t in('TLT','IEF'):
        y=yahoo(t); f=y.adj/y.close; n=(y.open*f/y.adj.shift(1)-1); d_=y.close/y.open-1; p=pos(y.index)
        print(' ',t,{int(j):('%.3f | %.3f'%(100*n[p==j].mean(),100*d_[p==j].mean())) for j in(5,4,3,2,1,0)},'other days %.3f | %.3f'%(100*n[p>2].mean(),100*d_[p>2].mean()),'error ~%.3f | %.3f'%(100*n[p<3].std()/275**.5,100*d_[p<3].std()/275**.5)); q=d_[(p==0)]; print('    last day, day part: to 2014 %.3f, since 2015 %.3f'%(100*q[:'2014'].mean(),100*q['2015':].mean()))
