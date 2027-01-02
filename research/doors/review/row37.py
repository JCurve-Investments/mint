"""The .37 row: own option price model (fitted on put.py's held puts, three windows), own package on 1928-2025 paths, own search over sizes; MINT histories and links are barrier/third's (the assumption under test, not rebuilt)."""
import sys,os,pickle; sys.dont_write_bytecode=True; R0='/home/user/mint/research/'
import numpy as np,pandas as pd
from scipy.special import ndtr as N
def put(F,K,v,T): s=np.maximum(v*np.sqrt(np.maximum(T,1e-9)),1e-6); d=np.log(F/K)/s+s/2; return K*N(s-d)-F*N(-d)
def iv(p,F,K,T):
    a=np.full(len(K),.01); b=np.full(len(K),3.)
    for _ in range(40): h=(a+b)/2; l=put(F,K,h,T)<p; a=np.where(l,h,a); b=np.where(l,b,h)
    return (a+b)/2
def st(r): v=lambda h:(r**2).ewm(halflife=h,min_periods=20).mean()**.5*252**.5; return pd.DataFrame(dict(a=v(10),b=v(60),c=v(250),d=r.rolling(20,min_periods=5).sum())).bfill()
def reg(X,z,T): q=np.sqrt(T)[:,None]; z=np.clip(z,-2.5,2.5); A=np.c_[np.ones(len(X)),X]; return np.c_[A,A*q,z,z*z,z*q[:,0],z*X[:,1],z**3]
def fit():
    m='spy'; U=pd.read_parquet('/tmp/opt/spy.U.ok'); U.index=pd.to_datetime(U.date); U=U.sort_index(); U=U[~U.index.duplicated()][:'2025-06-30']; S=U.close.astype(float); r=(S*U.split_coefficient.astype(float).fillna(1)+U.dividend_amount.astype(float).fillna(0))/S.shift(1)-1; X=st(r); t=pd.to_numeric(pd.read_csv('/tmp/core/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100; tb=t.reindex(S.index,method='ffill'); O=[]
    for y in range(2009,2026):
        d=pd.read_parquet(f'/tmp/optfull/spy.{y}.ok'); d=d[(d.date.dt.weekday==2)&(d.ask>d.bid)&(d.bid>0)&(d.date<='2025-06-30')]; n=(d.expiration-d.date).dt.days; d=d[(n>=10)&(n<=430)].drop_duplicates(['date','expiration','strike','call']); d['mid']=(d.bid+d.ask)/2; k=['date','expiration','strike']; a=d[d.call].merge(d[~d.call],on=k,suffixes=('','p')); a['x']=(a.mid-a.midp).abs(); a=a.loc[a.groupby(['date','expiration']).x.idxmin()]; T=(a.expiration-a.date).dt.days/365; a['F']=a.strike+(a.mid-a.midp)*np.exp(a.date.map(tb)*T); a['S']=a.date.map(S); a=a[(a.F/a.S-1).abs()<.06]
        p=d[~d.call].merge(a[['date','expiration','F','S']],on=['date','expiration']); p=p[(p.strike/p.F).between(.6,1.5)]; p=p.sample(min(len(p),12000),random_state=1); O.append(p)
    P=pd.concat(O); T=((P.expiration-P.date).dt.days/365).values; df=np.exp(-P.date.map(tb).values*T); P['iv']=iv((P.mid/df).values,P.F.values,P.strike.values.astype(float),T); P['T']=T; x=X.reindex(P.date).values; P['z']=np.log(P.strike/P.F).values/np.sqrt(T)/np.maximum(x[:,1],.08); ok=(P.iv>.04)&(P.iv<1.5)&(P.z.abs()<2.5); P,x=P[ok],x[ok.values]; C={}
    for a,b in((2009,2016),(2017,2025),(2009,2025)): q=(P.date.dt.year>=a)&(P.date.dt.year<=b); A=reg(x[q.values],P.z[q].values,P['T'][q].values); w=np.linalg.lstsq(A,P.iv[q].values,rcond=None)[0]; C[a,b]=w; print('volatility fit',a,b,'error',round((P.iv[q]-A@w).std(),4),'R2',round(1-(P.iv[q]-A@w).var()/P.iv[q].var(),3))
    return C,r,tb
def vol(w,x,z,T): return np.clip(reg(x,z,T)@w,.06,1.2)
def package(ex,w,half=.0009,crash=.2):
    """put at the price for a year, 1/252 bought daily; change of value per share value; loss relief in a crash"""
    P=np.cumprod(1+ex.values); x=st(ex).values; n=252; m=len(P); o=np.zeros(m); rel=np.zeros(m); z0=np.zeros(m); prev=put(P,P,vol(w,x,z0,np.ones(m)),1.)
    for s in range(1,n+1):
        j=np.arange(s,m); k=j-s; T=(n-s)/n; F=P[j]
        if s<n: z=np.log(P[k]/F)/np.sqrt(T)/np.maximum(x[j,1],.08); v=vol(w,x[j],z,np.full(len(j),T)); V=put(F,P[k],v,T); rel[j]+=(put(F*(1-crash),P[k],v,T)-V)/F/n
        else: V=np.maximum(P[k]-F,0)
        o[j]+=(V-prev[k])/n/P[j-1]; prev[k]=V
    return pd.Series(o-half/n*1.0,ex.index),pd.Series(rel,ex.index)
def eng(u,gap,hs=0.):
    w=(.10/(u.ewm(halflife=20).std()*252**.5)).clip(upper=1).fillna(0); w.iloc[:60]=0; h=np.zeros(len(w)); c=0.
    for i,a in enumerate(w.values):
        if abs(a-c)>.2*max(a,1e-9): c=a
        h[i]=c
    h=pd.Series(h,u.index); H=h.shift(1).fillna(0); return H*u-h.diff().abs().fillna(0)*(.0005+hs)-H*.001*gap/365,H
if __name__=='__main__':
    C,rS,tb=fit(); pickle.dump(C,open('/tmp/rv/vol.pkl','wb'))
    # check on the real record
    gp=pd.Series(rS.index,rS.index).diff().dt.days.fillna(1); ex=(rS-tb.shift(1)*gp/360).fillna(0); A=pd.read_pickle('/tmp/rv/put_spy.pkl'); sr=lambda x:x.mean()/x.std()*252**.5
    for k,w in C.items():
        o,_=package(ex,w); e,_=eng(ex+o,gp,.0009); f,_=eng(ex,gp); print('model',k,{f'{a}-{b}':f"model gap {sr(e[a:b])-sr(f[a:b]):+.2f} cost {-25200*o[a:b].mean():.1f}; real gap {sr(A.p[a:b])-sr(A.f[a:b]):+.2f}; link {A.p[a:b].corr(e[a:b]):.2f}" for a,b in(('2009-07','2016'),('2017','2025'),('2009-07','2025'))})
    sys.path.insert(0,R0+'barrier/third/'); import joint as J; n=int(sys.argv[1]); J.N=n; t=J.t; CAL=pd.date_range('1928-04-01','2025-06-30'); cal=lambda x:x.reindex(CAL).fillna(0.).values; mon=lambda e:pd.Series(cal(e),CAL).resample('ME').sum(); rw=lambda e:(lambda m:m.mean()*12/(m.std()*12**.5))(mon(e))
    X0=(t.r.fillna(0)-t.tb); f0,H0=eng(X0,t.gap); sw=mon(f0).std()*12**.5; L=len(CAL)/365.25
    def paths(Rw,w,shift=0.):
        d=(f0[CAL[0]:].sum()/L-Rw*sw)/(H0[CAL[0]:].sum()/L); x=X0-d; f,Hf=eng(x,t.gap); O={'plain':(f,Hf*.2)}
        o,rel=package(x,w); p,Hp=eng(x+o,t.gap,.0009); 
        if shift is not None and shift!=0.: s_=mon(p).std()*12**.5; p=p+shift*s_*p.ne(0)/p.ne(0)[CAL[0]:].sum()*L
        O['put']=(p,Hp*(.2-rel)); return O
    def run(tag,plan,Rw,w,sS=11,sE=77,shift=0.,grid=(.05,.1,.15,.2,.25,.3,.35,.4,.45,.5,.6,.7),hit=.10,scr=1.,every=10):
        S=J.share(seed=sS); ev=np.argwhere(np.random.default_rng(sE).random((n,J.D),dtype=np.float32)<1/(365*every)); M=J.MINT(plan); E,_=J.join(M,S,0.); del M; E[ev[:,0],ev[:,1]]-=hit; tg=J.med(J.T/365+.52*E); b=J.meas(J.T/365+.52*E)
        for nm,(e,lo) in paths(Rw,w,shift).items():
            F=cal(e).astype(np.float32)[S['i']]+(.15*S['u']*sw/365).astype(np.float32)[:,None]; l=lo.reindex(CAL).ffill().fillna(0).values.astype(np.float32); F[ev[:,0],ev[:,1]]-=scr*l[S['i'][ev[:,0],ev[:,1]]]; Z=[]
            for s in grid:
                m=J.solve(E,F,s,tg)
                if m is None: continue
                q=J.meas(J.T/365+m*E+s*F); Z.append((s,m,100*(q['fall']/b['fall']-1),q['lose']-b['lose']))
            g=max(Z,key=lambda z:min(-z[2]/10,-z[3]/3)); a=[z for z in Z if z[0]<=.45]; g2=max(a,key=lambda z:min(-z[2]/10,-z[3]/3)); print(f'{tag} MINT {plan} {nm}: net reward {rw(e):.2f} day loss {100*l.mean():.1f}% best size {g[0]} mint {g[1]:.2f}: fall {g[2]:+.1f} years {g[3]:+.1f} | sizes up to .45: {g2[0]} {g2[2]:+.1f} {g2[3]:+.1f} | passing sizes {[z[0] for z in Z if z[2]<=-10 and z[3]<=-3]}',flush=True); del F
    w1,w2,w3=C[2009,2016],C[2017,2025],C[2009,2025]
    run('.37 late prices',.10,.37,w2); run('.37 late, other draws',.10,.37,w2,23,78); run('.37 whole-record prices',.10,.37,w3); run('.37 early prices',.10,.37,w1); run('.37 late, MINT 12',.12,.37,w2); run('.26 late',.10,.26,w2); run('.26 whole',.10,.26,w3); run('.37 late, day once in 20 years',.10,.37,w2,every=20)
