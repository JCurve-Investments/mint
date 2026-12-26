"""Independent rebuild of V1 (volatility forecast, monthly risk miss) from raw Binance hourly zips."""
import glob,zipfile,io,numpy as np,pandas as pd,json
R="/tmp/e8/raw/"
def load(pat):
    o=[]
    for f in sorted(glob.glob(pat)):
        z=zipfile.ZipFile(f); d=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),header=None)
        d=d[pd.to_numeric(d[0],errors='coerce').notna()].astype(float); t=d[0].where(d[0]<1e14,d[0]/1000)
        o.append(pd.Series(d[4].values,pd.to_datetime(t,unit='ms')))
    c=pd.concat(o).sort_index(); c=c[~c.index.duplicated()]; assert c.index.max()<pd.Timestamp('2025-07-01'); return c
def days(c):
    c=c.resample('1h').last().ffill(); r=np.log(c).diff(); rv=(r**2).groupby(r.index.floor('D')).sum(); cl=c.groupby(c.index.floor('D')).last()
    return pd.DataFrame(dict(rv=rv.clip(lower=1e-7),r=cl.pct_change(),c=cl))
ew=lambda x,h: x.ewm(halflife=h,adjust=False).mean().shift(1)
def X(d): l=np.log(d.rv); return pd.DataFrame({'c':1.,'1':l,'5':np.log(d.rv.rolling(5).mean()),'22':np.log(d.rv.rolling(22).mean())}).shift(1)
B=days(load(R+"spot/*.zip")); x=X(B); y=np.log(B.rv); k=(x.notna().all(axis=1))&y.notna()&(B.index<'2022'); w=np.linalg.lstsq(x[k].values,y[k].values,rcond=None)[0]
s2=(y[k]-x[k]@w).var()
def fc(d):
    F=dict(today_d20=ew(d.r**2,20),d10=ew(d.r**2,10),d5=ew(d.r**2,5),h20=ew(d.rv,20),h10=ew(d.rv,10),h5=ew(d.rv,5),h3=ew(d.rv,3),h2=ew(d.rv,2),yest=d.rv.shift(1),har=np.exp(X(d)@w+s2/2))
    o={}
    for n,f in F.items(): q=(d.rv/f).rolling(250,min_periods=60).mean().shift(1); o[n]=f*q
    o['const']=d.rv.expanding(60).mean().shift(1)
    return pd.DataFrame(o)
def miss(d,f,kind='h',lag=0,start='2022-04-01'):
    f=f.shift(lag); v=(d.rv if kind=='h' else d.r**2); z=f.rdiv(v,axis=0)[start:].dropna(); g=z.groupby(z.index.to_period('M')); return (.5*np.log(g.mean()))[g.size()>=20]
C="ADA AVAX BCH DOGE DOT LINK LTC SOL XRP".split(); DD={c:days(load(R+f"coins/{c}/*.zip")) for c in C}
if __name__=="__main__":
    print("first/last",{c:(str(d.index[0])[:10],str(d.index[-1])[:10],len(d)) for c,d in DD.items()}); print('HAR w',w)
    FF={c:fc(d) for c,d in DD.items()}
    for kind in 'hd':
      for lag in (0,1):
        T=pd.DataFrame({c:miss(DD[c],FF[c],kind,lag).abs().mean() for c in C}).T
        print(kind,'lag',lag); print(T.mean().round(3).to_string()); 
        if kind=='h' and lag==0: print(T.round(3).to_string())
    M={n:pd.DataFrame({c:miss(DD[c],FF[c])[n].abs() for c in C}) for n in ('today_d20','h20','h5','h3','har')}
    dif=(M['today_d20']-M['har']); print('months',len(dif)); m=dif.mean(axis=1); print('mean gain',m.mean(),'by year',m.groupby(m.index.year).mean().round(3).to_dict(),'share months >0',(m>0).mean())
    ev=np.linalg.eigvalsh(dif.dropna().corr()); print('mean corr of coin gains',dif.corr().values[np.triu_indices(9,1)].mean(),'effective coins',ev.sum()**2/(ev**2).sum(),'n',len(dif.dropna()))
    rng=np.random.default_rng(0)
    def bs(a,L=3):
        a=a.values;n=len(a);k=n//L;i=rng.integers(0,n-L+1,(5000,k)); c=np.r_[0,np.cumsum(a)]; return ((c[i+L]-c[i]).sum(1)/(k*L)).std()
    print('se',bs(m)); 
    for n in ('h20','h5','h3'):
        a=(M[n]-M['har']).mean(axis=1); print(n,'minus har',a.mean(),bs(a),'coins better',int(((M[n]-M['har']).mean()>0).sum()))
    # signed / decomposition
    print('signed bias', {n:float(np.mean([miss(DD[c],FF[c])[n].mean() for c in C])) for n in M})
    # money: vol-targeted trend rule and vol-targeted long, 40% target, clip 1, net of .15% a side
    def book(d,f,trend,cap=1.,step=0.,cost=.0015,tgt=.4):
        s=(tgt/np.sqrt(f*365)).clip(upper=cap); 
        if trend: s=s*(d.c.shift(1)/d.c.shift(31)>1)
        s=s['2022-04-01':].fillna(0); h=np.zeros(len(s)); p=0.
        for i,v in enumerate(s.values):
            if abs(v-p)>step or (v==0 and p>0): p=v
            h[i]=p
        h=pd.Series(h,s.index); return h*d.r.reindex(h.index).fillna(0)-h.diff().abs().fillna(h.iloc[0])*cost
    for trend in (0,1):
      for cap,step in ((9,0),(1,.1),(.85,.2)):
        res={}
        for n in ('today_d20','h5','har'):
            P=pd.DataFrame({c:book(DD[c],FF[c][n],trend,cap,step) for c in C}); 
            scale=lambda x: x*(.10/ (x.std()*365**.5))
            dd=[]; sh=[]; mr=[]
            for c in C:
                q=scale(P[c]);e=(1+q).cumprod();dd.append((e/e.cummax()-1).min());sh.append(q.mean()/q.std()*365**.5)
            q=scale(P.mean(axis=1));e=(1+q).cumprod(); res[n]=dict(sharpe=np.mean(sh),dd=np.mean(dd),booksharpe=q.mean()/q.std()*365**.5,bookdd=(e/e.cummax()-1).min(),pts=q.mean()*36500)
            res[n]['_P']=q
        g=(res['har'].pop('_P')-res['today_d20']['_P']); L=91; a=g.values; c_=np.r_[0,np.cumsum(a)]; i=rng.integers(0,len(a)-L+1,(4000,len(a)//L)); se=((c_[i+L]-c_[i]).sum(1)/(len(a)//L*L)).std()*36500
        [r.pop('_P',0) for r in res.values()]; print('trend' if trend else 'long',cap,step); print(pd.DataFrame(res).round(3).to_string()); print('  equal-risk gain HAR-today pts/yr',round(g.mean()*36500,2),'se',round(se,2))
    # money for BTC itself
    f=fc(B)
    print('BTC miss',{n:round(v,3) for n,v in miss(B,f,start='2022-01-01').abs().mean().items()})
    # robustness of the equal-risk cost on the coins
    for step,cap in((0,9),(.2,.85)):
        qq={n:pd.DataFrame({c:book(DD[c],FF[c][n],1,cap,step) for c in C}).mean(axis=1) for n in('today_d20','har','h5')}
        a=qq['today_d20']
        for n in('har','h5'):
            q=qq[n]*a.std()/qq[n].std(); k=.1/(a.std()*365**.5); d=(q-a)*k*36500; y=d.groupby(d.index.year).mean(); top=d.groupby(d.index.to_period('M')).sum()/365; print(n,step,'by year',y.round(1).to_dict(),'coins better',sum((lambda u,v:u.mean()/u.std()>v.mean()/v.std())(book(DD[c],FF[c][n],1,cap,step),book(DD[c],FF[c]['today_d20'],1,cap,step)) for c in C),'worst 3 months give',round(top.nsmallest(3).sum()/top.sum(),2),top.nsmallest(3).round(1).to_dict())
