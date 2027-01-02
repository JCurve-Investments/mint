"""Price surface from SPY mid quotes. fit(a,b) -> dict; used on histories that have no option quotes."""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from olib import *; import os,pickle
def state(r):
    """r: daily returns (Series). Known at that close."""
    v=lambda h:(r**2).ewm(halflife=h,min_periods=20).mean()**.5*252**.5
    X=pd.DataFrame({'a':v(10),'b':v(60),'c':v(250),'d':r.rolling(20,min_periods=5).sum()}); X['d-']=X.d.clip(upper=0); return X.bfill()
def AX(X,T): # regressors for the volatility at the price
    u=np.exp(-T/.25)[:,None]; B=np.c_[np.ones(len(X)),X]; return np.c_[B,B*u]
def SX(z,T): q=T**.5; z=np.clip(z,-3,2.2); return np.c_[z,z*q,z*z,z*z*q,z**3*(z<0),]
ZB=np.array([-3,-2,-1,-.5,0,.5,1,2.2]); TB=np.array([7,30,91,182,365])/365
def fit(a,b):
    S,r=under('spy'); X=state(r); P=pd.read_pickle('/tmp/optfull/p_spy.pkl').reset_index(); P=P[(P.date>=f'{a}')&(P.date<=f'{b}-12-31')&(P.n>=5)]; A=AX(X.reindex(P.date).values,P['T'].values); w=np.ones(len(P)); ca=np.linalg.lstsq(A,P.atm.values,rcond=None)[0]; fa=A@ca; r2=1-((P.atm-fa)**2).sum()/((P.atm-P.atm.mean())**2).sum(); err={L:(P.atm-fa)[(P.n>lo)&(P.n<hi)].agg(['mean','std']).round(4).tolist() for L,lo,hi in((30,20,45),(91,60,135),(365,260,430))}
    Q=[]
    for y in range(a,b+1):
        D=pd.read_parquet(f'/tmp/optfull/spy.{y}.ok'); D=D[D.date.dt.weekday==2]; D=D[(D.ask>D.bid)&(D.bid>0)].merge(P[['date','expiration','F','atm','T','df','n']],on=['date','expiration']); K=D.strike.astype(float); D=D[(K<D.F)!=D.call]; D['z']=np.log(D.strike/D.F)/(D.atm*D['T']**.5); D=D[(D.z>-3)&(D.z<2.2)&(D.n>=5)]; m=((D.bid.astype(float)+D.ask)/2/D.df).values; D['iv']=ivol(m,D.F.values,D.strike.values.astype(float),D['T'].values,D.call.values); D['vg']=vega(D.F.values,D.strike.values.astype(float),D.iv.values,D['T'].values); D['hs']=(D.ask-D.bid).astype(float)/2/D.df/D.vg; Q.append(D[(D.iv>.03)&(D.iv<3)][['date','n','T','z','iv','atm','hs']])
    Q=pd.concat(Q); w=1/Q.groupby(['date','n']).z.transform('size')**.5; B=SX(Q.z.values,Q['T'].values); cs=np.linalg.lstsq(B*w.values[:,None],((Q.iv/Q.atm-1)*w).values,rcond=None)[0]; Q['f']=1+B@cs
    zi=np.abs(Q.z.values[:,None]-ZB).argmin(1); ti=np.abs(np.sqrt(Q['T'].values)[:,None]-np.sqrt(TB)).argmin(1); H=pd.Series(Q.hs.clip(upper=.05).values).groupby([zi,ti]).mean().unstack(); H=H.reindex(index=range(len(ZB)),columns=range(len(TB))).ffill().bfill().values
    dev=(Q.iv/Q.atm-Q.f).groupby([zi,ti]).mean().unstack().round(3)
    return dict(ca=ca,cs=cs,H=H,r2=r2,err=err,dev=dev,smile=pd.Series(1+SX(np.repeat(ZB,5),np.tile(TB,8))@cs).values.reshape(8,5).round(2))
def atm(M,X,T): return np.maximum(AX(X,T)@M['ca'],.06)
def smile(M,z,T): return np.clip(1+SX(z,T)@M['cs'],.5,3)
def half(M,z,T):
    """half spread in volatility (fraction)"""
    zi=np.interp(z,ZB,np.arange(8.)); ti=np.interp(np.sqrt(T),np.sqrt(TB),np.arange(5.)); a=np.floor(zi).astype(int).clip(0,6); b=np.floor(ti).astype(int).clip(0,3); u=zi-a; v=ti-b; H=M['H']; return (1-u)*((1-v)*H[a,b]+v*H[a,b+1])+u*((1-v)*H[a+1,b]+v*H[a+1,b+1])
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); M=fit(a,b); pickle.dump(M,open(f'/tmp/optfull/surf_{a}.pkl','wb')); print('R2 of volatility at the price %.3f; error mean, sd by length'%M['r2'],M['err']); print('smile (rows z',ZB,')\n',M['smile'],'\nmisfit\n',M['dev'].to_string(),'\nhalf spread, points\n',(100*M['H']).round(2)); print(M['ca'].round(3))
