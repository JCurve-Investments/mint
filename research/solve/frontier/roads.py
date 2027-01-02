"""Other roads: give up something else. World of doors/limits/frontier.py (blocks of 60 real days, mean cut to the plan). Simulation only."""
import numpy as np,pandas as pd
from scipy.stats import norm
B='/home/user/mint/research/bottle2/'; b=pd.read_csv(B+'base_btc.csv',index_col=0,parse_dates=True); g=pd.read_csv(B+'base_gold.csv',index_col=0,parse_dates=True); I=pd.date_range('2015-10-01','2025-06-30'); b=b.reindex(I); S=b.close.ffill().shift(-1).ffill(); h=b.held.fillna(0).values; r=(S/b.close.ffill()-1).values; TB=.04; tb=TB/365
eb=b.e1.fillna(0).values-b.tb.fillna(0).values; gt=g.tb.reindex(I).fillna(0).values; eg=g.e1.reindex(I).fillna(0).values-gt
P0=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time'],index_col='open_time').close.resample('D').last(); vol=((np.log(P0).diff()**2).ewm(halflife=20).mean()**.5*365**.5).reindex(I).ffill().shift(-1).ffill().values
# held on day t: is it the size that earned day t? check
k0=np.corrcoef(h*r,eb)[0,1]; k1=np.corrcoef(np.r_[0,h[:-1]]*r,eb)[0,1]; 
H=h if k0>k1 else np.r_[0,h[:-1]]; print('size that earns the day: same row' if k0>k1 else 'row before',round(k0,3),round(k1,3))
# row t of the file earns the move from close t to close t+1
def bs(S,K,t,v,c=1):
    t=max(t,1e-6); F=S*np.exp(TB*t); s=v*t**.5; d=(np.log(F/K)+s*s/2)/s; D=np.exp(-TB*t); return D*(F*norm.cdf(d)-K*norm.cdf(d-s)) if c>0 else D*(K*norm.cdf(s-d)-F*norm.cdf(-d))
LEG=dict(call=[(1,0.,1,1.045)],spread=[(1,0.,1,1.045),(-1,.20,1,1.128)],covered=[(-1,.15,1,1.089)],collar=[(-1,.15,1,1.089),(1,-.10,-1,1.071)]); COIN=dict(call=0,spread=0,covered=1,collar=1)
def prep(plan,mult=1.,spread=.01,L=30):
    f=.5*(eb+eg); tot=np.log((1+plan)/(1+TB))/365+f.var()/2; mg=np.log(1.06/1.04)/365+eg.var()/2; mb=2*tot-mg; de=(eb.mean()-mb)/H.mean(); ra=r-de*(H>0); Sx=np.cumprod(1+ra); E1=eb-de*H; G=eg-eg.mean()+mg; O={'MINT':E1}
    for nm,legs in LEG.items():
        x=np.zeros(len(I)); on=False
        for t in range(1,len(I)):
            if on:
                v1=sum(q*n*bs(Sx[t],K,(T0+L-t)/365,vol[t]*c,cp) for q,n,K,cp,c in pos); x[t]=(v1-v0)-prem*0; x[t]-=max(v0,0)*tb; v0=v1
            if COIN[nm]: x[t]+=E1[t]
            want=H[min(t+1,len(I)-1)]
            if on and (want==0 or t>=T0+L-1):
                if want==0: x[t]-=sum(abs(q)*n*abs(bs(Sx[t],K,(T0+L-t)/365,vol[t]*c+spread*mult,cp)-bs(Sx[t],K,(T0+L-t)/365,vol[t]*c,cp)) for q,n,K,cp,c in pos)
                on=False
            if not on and want>0:
                T0=t; n=want/Sx[t]; pos=[(q,n,Sx[t]*(1+m),cp,c*mult if q>0 else c/mult) for q,m,cp,c in legs]; v0=sum(q*n*bs(Sx[t],K,L/365,vol[t]*c,cp) for q,n,K,cp,c in pos); prem=v0; x[t]-=sum(abs(q)*n*abs(bs(Sx[t],K,L/365,vol[t]*c+spread,cp)-bs(Sx[t],K,L/365,vol[t]*c,cp)) for q,n,K,cp,c in pos); on=True
        O[nm]=x
    return O,G
rng=np.random.default_rng(5); N,Y,k=3000,10,60; m=Y*365; s=rng.integers(0,len(I)-k,(N,m//k+1)); IDX=np.concatenate([(s+j)[:,:,None] for j in range(k)],2).reshape(N,-1)[:,:m]; J=rng.random((N,m))<.019/365
def meas(X):
    W=np.cumprod(1+X,1); dd=(1-W/np.maximum(np.maximum.accumulate(W,1),1)).max(1); yr=np.c_[W[:,364],W[:,729::365]/W[:,364:-365:365]]-1; lg=np.log(W[:,-1])/10; return dict(med=100*(np.exp(np.median(lg))-1),avg=100*(np.exp(lg.mean())-1),top10=100*(np.exp(np.quantile(lg,.9))-1),fall=100*np.median(dd),fall95=100*np.quantile(dd,.95),lose=100*(yr<0).mean(),worst=100*np.quantile(yr,.01))
def solve(f,L,hi=1.5):
    lo=0.;
    for _ in range(11):
        a=(lo+hi)/2; z=meas(f(a)); lo,hi=(a,hi) if z['fall']<L else (lo,a)
    return lo,meas(f(lo))
R=[]
def put(plan,nm,L,a,z): d=dict(plan=plan,road=nm,target=L,size=round(a,3),**{q:round(v,2) for q,v in z.items()}); R.append(d); print(' '.join(f'{x}={y}' for x,y in d.items()),flush=True)
if __name__=='__main__':
    for plan in(.14,.10):
        O,G=prep(plan); O2,_=prep(plan,1.1)
        if plan==.14: print('yearly pay above bills / swing, Bitcoin half unit:',{q:(round(36500*v.mean(),1),round(100*v.std()*365**.5,1),'worst day %.1f'%(100*v.min())) for q,v in O.items()})
        M=.5*(O['MINT']+G)[IDX]-.06*J
        for L in(2,5):
            put(plan,'MINT + bills',L,*solve(lambda a:tb+a*M,L))
            for nm in LEG:
                X=.5*(O[nm]+G)[IDX]-(0 if not COIN[nm] else .06*J); put(plan,nm+(' (no exchange loss)' if not COIN[nm] else ''),L,*solve(lambda a:tb+a*X,L,3.))
            for nm in('call','spread'): X=.5*(O2[nm]+G)[IDX]; put(plan,nm+' options 10% dearer',L,*solve(lambda a:tb+a*X,L,3.))
            # B2 only this year's gains and interest at risk
            def house(a,mult,stop=None):
                W=np.ones(N); X=np.zeros((N,m),np.float32); P0=W.copy()
                for t in range(m):
                    d=t%365
                    if d==0: F0=W*(1-a)
                    fl=F0*np.exp(-tb*(365-d)); e=np.clip(mult*(W-fl)/W,0,1); X[:,t]=e*M[:,t]+tb; W=W*(1+X[:,t])
                return X
            for mu in(2,4): put(plan,f'B2 yearly floor moved by a, multiplier {mu}',L,*solve(lambda a:house(a,mu),L,.3))
            def peak(d,kk):   # B4 size in proportion to the distance from a floor under the highest value (theory's best form for a fall limit)
                W=np.ones(N); Mx=W.copy(); X=np.zeros((N,m),np.float32)
                for t in range(m):
                    e=np.clip(kk*(1-(1-d)*Mx/W),0,1); X[:,t]=e*M[:,t]+tb; W=W*(1+X[:,t]); Mx=np.maximum(Mx,W)
                return X
            for kk in(2,4,8): put(plan,f'B4 floor under the peak, multiplier {kk}',L,*solve(lambda a:peak(a,kk),L,.5))
            def stake(a,each):   # B3 locked pot: a of the account in full MINT, never topped up; each: reset every January
                MM=np.cumprod(1+tb+M,1) 
                if not each: W=(1-a)*np.exp(tb*np.arange(1,m+1))+a*MM
                else:
                    W=np.ones((N,m)); w=np.ones(N)
                    for y in range(10): i=slice(365*y,365*y+365); q=np.cumprod(1+tb+M[:,i],1); W[:,i]=w[:,None]*((1-a)*np.exp(tb*np.arange(1,366))+a*q); w=W[:,365*y+364]
                return W/np.c_[np.ones(N),W[:,:-1]]-1
            put(plan,'B3 locked stake ten years',L,*solve(lambda a:stake(a,0),L,1.)); put(plan,'B3b stake set each January',L,*solve(lambda a:stake(a,1),L,1.))
    pd.DataFrame(R).to_csv('/home/user/mint/research/solve/frontier/roads.csv',index=False)
