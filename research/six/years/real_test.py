"""One opening of 2020 to June 2025, sizes frozen. All 24 Bitcoin order hours (6 phases of 4 a day) x 28 monthly reset days."""
from sim import *
from spec import *; import real; from rules5 import REAL,RD
def phase(h):
    p=REAL.p[h::6]; n=(len(p)-1)//4*4; p=p[:n+1]; L=REAL.L[h:h+6*n].reshape(-1,6).min(1); D=n//4
    B=dict(asset='btc',p=p.astype(float),lo=np.minimum(L/p[:-1],1.),ir=REAL.ir[:D]*365,fund=np.zeros(D),hurt=np.ones(n),stop=np.zeros(n,bool),fail=None,S0=0,days=RD[:D])
    w,V=weights(B); r,l=one(B,w['E1'],V); d=pd.DatetimeIndex(RD[:D]); return pd.DataFrame(dict(e1=r,held=w['E1'].reshape(-1,4).mean(1)[:len(r)],tb=(B['ir']/365)[:len(r)]),index=d[:len(r)])
def account(X,w,day,gross=False):
    """w: dict of weights; parts drift between monthly reset days; streams and crash orders act on the whole account; rest in T-bills"""
    tb=X.tb.values; parts={'btc':(X.g_btc+X.idle_btc*X.tb).values,'gold':(X.g_gold+X.idle_gold*X.tb).values,**{k:X[k].values+tb for k in('merger','float','cat','shares')}}
    k=[a for a in w if a in parts]; M=np.array([parts[a] for a in k]+[tb]).T; cr=w.get('crash',0); v=np.array([w[a] for a in k]); v=np.r_[v,1-v.sum()]; ov=sum(w[a]*X[a].values for a in w if a in STREAM)+0*tb
    if cr: ov=ov+cr*10*X.crash.values*CR-cr*tb
    h=v.copy(); o=np.zeros(len(M)); d=X.index.day.values
    for t in range(len(M)):
        if d[t]==day: h=v*h.sum()
        a=h.sum(); h=h*(1+M[t]); h[-1]+=a*ov[t]; o[t]=h.sum()/a-1
    return pd.Series(o,X.index)
MIX=dict(btc=.23,gold=.23,crash=.10,dips=.10,carry=.10,merger=.10,float=.20); RIV=dict(btc=.26,gold=.26)
def meas(x,tb):
    w=(1+x).cumprod(); w0=pd.concat([pd.Series([1.],[x.index[0]-pd.Timedelta('1D')]),w]); s=[d for d in pd.date_range(x.index[0],x.index[-1]-pd.DateOffset(years=1)+pd.Timedelta('1D'),freq='MS')]; q=np.array([w0[d+pd.DateOffset(years=1)-pd.Timedelta('1D')]/w0[d-pd.Timedelta('1D')]-1 for d in s]); y=(1+x).groupby(x.index.year).prod()-1; e=x-tb
    return dict(ret=100*(w.iloc[-1]**(365/len(w))-1),fall=100*(1-w0/w0.cummax()).max(),sharpe=e.mean()/e.std()*365**.5,lost12=100*(q<0).mean(),worst12=100*q.min(),losing=(y<0).sum(),**{str(k):100*v for k,v in y.items()})
def gain(x,y,tb,n=4000):
    a=(x-tb).values; b=(y-tb).values; f=lambda a,b:(a.mean(-1)/a.std(-1)-b.mean(-1)/b.std(-1))*b.std()*36500; J=blocks(np.random.default_rng(7),n,len(a),len(a),91); return f(a,b),f(a[J],b[J]).std()
if __name__=='__main__':
    P0=[load(phase(h)) for h in range(6)]; out={}
    for lab,(a,z) in {'to 2019 (choice years)':(A,'2019-12-31'),'2020 to June 2025 (opened once)':('2020-01-01',Z)}.items():
        R=[]; G=[]; keep={}
        for h,X1 in enumerate(P0):
            X=X1[a:z]; CR=.0056/365/load.crash if False else 1.
            m=X.crash.mean()*36500; CR=.56/m if m>.56 else 1.                     # crash orders never counted above the plan's gross .56 a year
            globals()['CR']=CR
            for d in(range(1,29) if h==0 else (1,8,15,22)):
                x=account(X,MIX,d); y=account(X,RIV,d); g,e=gain(x,y,X.tb,400); G.append((h,d,g)); R+=[dict(form='MIX',**meas(x,X.tb)),dict(form='rival .52',**meas(y,X.tb))]
                keep.setdefault('x',[]).append(x.values); keep.setdefault('y',[]).append(y.values)
        t=pd.DataFrame(R).groupby('form').mean().T; print('==',lab,'crash scaled',round(CR,2)); print(t.round(1).to_string())
        G=pd.DataFrame(G,columns=['h','d','g']); print('by phase',G.groupby('h').g.mean().round(2).tolist(),'spread over reset days',G[G.h==0].g.std().round(2))
        x=np.mean(keep['x'],0); y=np.mean(keep['y'],0); g,e=gain(pd.Series(x),pd.Series(y),pd.Series(X.tb.values)); print('gain at equal swing, mean of versions',round(G.g.mean(),2),'error',round(e,2)); out[lab]=t; t.to_csv(f'out_real_{lab[:4].strip()}.csv')
        c=pd.DataFrame({'mint':.5*(X.g_btc+X.g_gold),**{k:X[k] for k in('dips','carry','merger','float','crash')}}).resample('W-FRI').sum(); print(c.corr().round(2).iloc[0].to_dict(),(X[['dips','carry','merger','float','breadth','monthend','cat']].mean()*36500).round(1).to_dict())
