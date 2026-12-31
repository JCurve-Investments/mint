"""Part 2. Capped 21-session variance contract and iron condor, all open parts can lose at most 2% of the account."""
from lib import *
H=21; YS=252.
MK={'GLD':'GVZCLS','USO':'OVXCLS','SLV':'VXSLVCLS','FXE':'EVZCLS','EEM':'VXEEMCLS','EWZ':'VXEWZCLS','FXI':'VXFXICLS','GDX':'VXGDXCLS','XLE':'VXXLECLS','QQQ':'VXNCLS','IWM':'RVXCLS','DIA':'VXDCLS','SPY':'VIXCLS'}
G0=base('gold')
def frame(m):
    p=px(m).adj; v=fred(MK[m]); i=p.index[p.index>=v.index[0]]; i=i[i<=v.index[-1]]; X=pd.DataFrame(dict(S=p,r=np.log(p).diff())); c=np.log(p); sd=X.r.rolling(60).std(); X['side']=(c-c.shift(60)).abs()<.5*sd*60**.5
    X['off']=(p.rolling(50).mean()<p.rolling(200).mean()) if m!='GLD' else (G0.held.reindex(p.index).ffill()<.05)
    q=p.index.to_period('Q'); d=c.shift(-1)-c; X['oracle']=(d.groupby(q).transform('sum').abs()<.5*d.groupby(q).transform('std')*d.groupby(q).transform('count')**.5); X=X.loc[i]; X['V']=v.reindex(i).ffill()/100; X=X[X.V>0]; X['gate']=(X.side|X.off).shift(1).fillna(False).astype(bool); return X
def var(X,cost=.01,cap=2.,on=None):
    """daily profit as a share of the account, and the end result of each part (share of its own largest loss)"""
    n=len(X); r2=np.nan_to_num(X.r.values)**2*YS; V=X.V.values; on=np.ones(n,bool) if on is None else np.asarray(on); P=np.zeros(n); end=np.full(n,np.nan); K=np.maximum(V-cost,.02); ml=(cap*cap-1)*K/2
    for i in np.flatnonzero(on[:n-1]):
        h=min(H,n-1-i); a=np.cumsum(r2[i+1:i+1+h])/H; j=np.arange(1,h+1); mark=a+(H-j)/H*V[i+j]**2; mark[j==H]=a[j==H]; x=np.maximum((K[i]**2-mark)/(2*K[i]),-ml[i])/ml[i]; P[i+1:i+1+h]+=np.diff(np.r_[0,x])
        if h==H: end[i]=x[-1]
    return pd.Series(P*.02/H,X.index),pd.Series(end,X.index)
def condor(X,cost=.01,on=None,slope=.10,a=1.,b=2.):
    n=len(X); S=X.S.values; A=X.V.values*.95; T=H/YS; end=np.full(n,np.nan); on=np.ones(n,bool) if on is None else on.values; w=A*T**.5; P=np.zeros(n); Sv=X.S.values
    for i in np.flatnonzero(on[:n-H]):
        c=0.
        for z,cp,q in((-a,'P',1),(-b,'P',-1),(a,'C',1),(b,'C',-1)): v=A[i]*(1+slope*abs(z)); K=np.exp(z*w[i]); c+=q*bs(1,K,v,T,cp)-cost*vega(1,K,v,T)
        s=S[i+H]/S[i]; pay=max(np.exp(-a*w[i])-s,0)-max(np.exp(-b*w[i])-s,0)+max(s-np.exp(a*w[i]),0)-max(s-np.exp(b*w[i]),0); wid=max(np.exp(-a*w[i])-np.exp(-b*w[i]),np.exp(b*w[i])-np.exp(a*w[i])); end[i]=(c-pay)/(wid-c); P[i+H]+=end[i]
    return pd.Series(P*.02/H,X.index),pd.Series(end,X.index)
def yr(s,L=63): n=len(s)//L; b=s.values[-n*L:].reshape(n,L).mean(1); return 100*YS*s.mean(),100*YS*b.std(ddof=1)/n**.5
f=lambda t:'%+.2f (%.2f)'%t
if __name__=='__main__':
    F={m:frame(m) for m in MK}; rows=[]; D={}; print('GATE known at the time: share of days, and share of those days in truly sideways quarters'); g=F['GLD']; print(' gold off %.2f side %.2f either %.2f; precision %.2f against base rate %.2f'%(g.off.mean(),g.side.mean(),g.gate.mean(),g.oracle[g.gate].mean(),g.oracle.mean()))
    for m,X in F.items():
        o=dict(m=m,start=X.index[0].year)
        rv=(X.r**2).rolling(H).mean().shift(-H)**.5*YS**.5; X['prem']=100*(X.V-rv); o['imp-real']=X.prem.mean(); o['on gate']=X.prem[X.gate].mean(); o['off gate']=X.prem[~X.gate].mean()
        for nm,on in(('always',None),('gate',X.gate),('not gate',~X.gate),('oracle',X.oracle)): s,e=var(X,on=on); o[nm]=f(yr(s)); D[m,nm]=s; D[m,nm,'end']=e
        o['fall']=100*(D[m,'gate'].cumsum().cummax()-D[m,'gate'].cumsum()).max(); o['worst month']=100*D[m,'gate'].resample('ME').sum().min()
        for nm,c in(('cost 0',0.),('cost 2.2',.022)): o[nm]=f(yr(var(X,cost=c,on=X.gate)[0]))
        s,e=condor(X,on=X.gate); o['condor']=f(yr(s)); D[m,'condor']=s; o['condor c0']=f(yr(condor(X,cost=0,on=X.gate)[0])); rows.append(o)
    T=pd.DataFrame(rows).set_index('m'); T.to_csv(HERE+'out_income.csv'); pd.set_option('display.width',300); print(T.round(2).to_string())
    others=[m for m in MK if m!='GLD']
    for nm in('always','gate','not gate','oracle','condor'):
        P=pd.concat({m:D[m,nm] for m in others},axis=1); sd=pd.concat({m:D[m,'always'] for m in others},axis=1).std(); Q=(P/sd).mean(axis=1); q=yr(Q/Q.std()/100/YS**.5); sh=pd.concat({m:D[m,nm] for m in('USO','SLV','FXE','GDX')},axis=1); sh=(sh/sd[sh.columns]).mean(axis=1).dropna(); q2=yr(sh/sh.std()/100/YS**.5); print('POOL of 12, reward for risk',nm,'%.2f (%.2f); since 2013 %.2f (%.2f); not shares (oil, silver, euro, miners) %.2f (%.2f); mean points a year at 2%% cap %.2f'%(*q,*yr((Q/Q.std()/100/YS**.5)['2013':]),*q2,100*YS*P.mean(axis=1).mean()))
    s=D['GLD','gate']; print('gold gate minus rest, per part: gate %.3f rest %.3f'%(D['GLD','always','end'][F['GLD'].gate].mean(),D['GLD','always','end'][~F['GLD'].gate].mean()))
    print('gold by year, points: gate',(100*s.groupby(s.index.year).sum()).round(2).to_dict()); print(' implied-realised by year',F['GLD'].prem.groupby(F['GLD'].index.year).mean().round(1).to_dict())
    AP=pd.concat({m:F[m].prem for m in others},axis=1); print(' others by year',AP.mean(axis=1).groupby(AP.index.year).mean().round(1).to_dict())
    print('BY PERIOD implied-realised'); 
    for a,z in(('1990','1999'),('2000','2009'),('2010','2019'),('2020','2025')): print(a,z,{m:round(float(F[m].prem[a:z].mean()),1) for m in MK if len(F[m].prem[a:z])>250})
    print('BAD MONTHS, points of the account, always selling (gate)'); 
    for ms in(('2008-09','2008-11'),('2011-08','2011-09'),('2013-04','2013-06'),('2020-03','2020-03'),('2022-01','2022-12')): print(ms,{m:'%.2f (%.2f)'%(100*D[m,'always'][ms[0]:ms[1]].sum(),100*D[m,'gate'][ms[0]:ms[1]].sum()) for m in MK if len(D[m,'always'][ms[0]:ms[1]])>15})
    B=base('btc'); MG=(G0.e1-G0.tb); mb=(B.e1-B.tb).resample('ME').sum(); mg=MG.resample('ME').sum(); z=s.resample('ME').sum(); za=D['GLD','always'].resample('ME').sum(); fz=(mb+mg).dropna(); 
    print('LINK by month: gold half %.2f, bitcoin half %.2f, both %.2f; always selling %.2f; in the 12 worst months of both halves income is %.3f, usual %.3f'%(z.corr(mg),z.corr(mb),z.corr(fz),za.corr(mg),100*z.reindex(fz.nsmallest(12).index).mean(),100*z.mean()))
    L=G0.sideways.reindex(s.index).fillna(0).astype(bool); print('on truly sideways days %s ; other days %s'%(f(yr(s.where(L,0))),f(yr(s.where(~L,0)))))
    # real option prices: listed notes and the S&P put-write index
    print('REAL PRICES: profit beyond the asset, % a year of money in it'); tb=fred('DTB3')/100/YS
    for note,m in(('GLDI','GLD'),('SLVO','SLV'),('USOI','USO'),('PUT','SPY')):
        a=px(note).adj.pct_change(); u=px(m).adj.pct_change().reindex(a.index); t=tb.reindex(a.index).ffill(); x=(a-t).clip(-.2,.2); y=(u-t); be=lambda k:(x*y.shift(k)).ewm(halflife=126,min_periods=120).mean()/(y**2).ewm(halflife=126,min_periods=120).mean(); e=(x-be(0).shift(1)*y-be(1).shift(1)*y.shift(1)).dropna()
        p=px(m).adj; c=np.log(p); sd=c.diff().rolling(60).std(); si=((c-c.shift(60)).abs()<.5*sd*60**.5); of=(p.rolling(50).mean()<p.rolling(200).mean()) if m!='GLD' else (G0.held.reindex(p.index).ffill()<.05); g=(si|of).shift(1).reindex(e.index).fillna(False).astype(bool); q=p.index.to_period('Q'); d=c.shift(-1)-c; oc=(d.groupby(q).transform('sum').abs()<.5*d.groupby(q).transform('std')*d.groupby(q).transform('count')**.5).reindex(e.index).fillna(False)
        gg=np.array(g); wr=lambda k:(100*YS*e[k].mean(),100*YS*e[k].std()/k.sum()**.5); print(f' {note} from {e.index[0].date()}: all {f(yr(e))}; gate days {f(wr(gg))}; other days {f(wr(~gg))}; truly sideways quarters {f(wr(np.array(oc)))}; since 2013 {f(yr(e["2013":]))}')
