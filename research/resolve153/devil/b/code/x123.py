"""Three extra checks registered in PLAN.md. usage: x123.py x1|x2|x3"""
import sys,json
import numpy as np,pandas as pd
from scipy import stats as st
R='/tmp/e8/raw'; END=pd.Timestamp('2025-07-01')
def wk(x,k):
    x=pd.Series(np.asarray(x,float));m=x.groupby(np.asarray(k)).agg(['sum','size']);v=x.mean();e=float((((m['sum']-v*m['size'])**2).sum())**.5/len(x));return dict(v=round(float(v),3),se=round(e,3),p=round(float(st.norm.sf(v/e)),4),n=len(x),blocks=len(m))
def sr(x,L=91,B=3000,seed=8500001):
    x=np.asarray(pd.Series(x).dropna(),float);n=len(x);g=np.random.default_rng(seed);k=n//L;a=g.integers(0,n-L+1,(B,k));c=np.r_[0,x.cumsum()];c2=np.r_[0,(x*x).cumsum()];m=(c[a+L]-c[a]).sum(1)/(k*L);q=(c2[a+L]-c2[a]).sum(1)/(k*L);s=m/np.sqrt(q-m*m)*365**.5;v=x.mean()/x.std()*365**.5;e=s.std();return dict(sr=round(v,3),se=round(e,3),p=round(float(st.norm.sf(v/e)),4),years=round(n/365,1))
def coins():
    out="^(USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|UST|USTC|USDS|USDSB|AEUR|XUSD|USD1|AUD|EURI|SUSD|WBTC|WBETH|BNSOL)USDT$|(UP|DOWN|BULL|BEAR)USDT$"
    a=pd.read_parquet(f'{R}/income/coins.parquet',columns=['s','date','c','qv']);a['date']=pd.to_datetime(a.date);a=a[(a.date<END)&~a.s.str.contains(out)].drop_duplicates(['s','date']);f=lambda c:a.pivot(index='date',columns='s',values=c).asfreq('D');return f('c'),f('qv')
def x1():
    C,Q=coins();rk=Q.rolling(30,min_periods=30).mean().rank(axis=1,ascending=False);r=C.pct_change(fill_method=None).clip(-.6,1.5)
    mid=((rk>20)&(rk<=100)).sum()>300;lo=(rk>100)&(rk<=250)
    q=Q.where(Q>0);x=np.log(q.rolling(7,min_periods=5).mean()/q.rolling(182,min_periods=150).mean());m=x.shift(1).rolling(365,min_periods=90);z=((x-m.mean())/m.std()).clip(-3,3)
    v=(r.fillna(0)**2).ewm(halflife=20,min_periods=20).mean()**.5
    def bk(U,cost,late=0,side=None):
        zz=z.where(U).clip(-2.5,2.5); zz=zz if side is None else zz.clip(lower=0) if side>0 else zz.clip(upper=0)
        h=(zz*.1/365**.5/v).clip(-1.5,1.5).fillna(0).shift(1+late).fillna(0);x_=(h*r.fillna(0)-h.diff().abs().fillna(0)*cost)
        k=(U.shift(1,fill_value=False))&r.notna();s=x_.where(k);n=k.sum(axis=1);keep=[c for c in x_ if (h[c]!=0).sum()>=200];sd=x_[keep].where(k[keep]).std();b_=(x_[keep]/sd).where(k[keep]).mean(axis=1);return b_[n>=5].dropna(),keep
    U=lo.copy();U.loc[:,mid]=False
    for nm,u in (('PRIMARY ranks 101-250, never in 21-100 panel',U),('ranks 21-100 (their panel, my code)',((rk>20)&(rk<=100))&pd.DataFrame(np.tile(mid.values,(len(rk),1)),rk.index,rk.columns)),('all ranks 101-250',lo)):
        u=u.astype(bool);a,k=bk(u,.0015);print(nm,'coins',len(k),str(a.index[0])[:10],'net',sr(a),'gross',sr(bk(u,0)[0]),'x2',sr(bk(u,.003)[0]),'late',sr(bk(u,.0015,1)[0])['sr'],'long side',sr(bk(u,.0015,side=1)[0])['sr'],'short side',sr(bk(u,.0015,side=-1)[0])['sr'])
        h=len(a)//2;print('   halves',sr(a[:h])['sr'],sr(a[h:])['sr'],'without best 10 days',sr(a.drop(a.nlargest(10).index))['sr'])
def x2():
    d=pd.read_parquet(f'{R}/r153_devilb/k15x.parquet')
    def run(th=5.,hold=96,lag=1,side=-1):
        L=[]
        for s,g in d.groupby('s'):
            g=g.drop_duplicates('t').sort_values('t');i=g.t.values//15;i0=i[0];c=np.full(i[-1]-i0+1,np.nan);c[i-i0]=g.c.values.astype(float);cf=pd.Series(c).ffill(limit=192).values;r=np.full(len(c),np.nan);r[1:]=np.diff(np.log(c));u=np.sqrt(pd.Series(r*r).rolling(672,min_periods=538).mean().shift(1)).values;fw=np.full(len(c),np.nan);fw[:-hold]=c[hold:]/c[:-hold]-1;qt=(i0+np.arange(len(c)))//8736;ord_=pd.Series(fw).groupby(qt).mean();free=0
            for j in np.flatnonzero(np.nan_to_num(side*r/u)>th):
                if j<free or j+lag+hold>=len(c):continue
                free=j+hold+lag;p,e=c[j+lag],cf[j+lag+hold]
                if np.isfinite(p) and np.isfinite(e):L.append((s,i0+j,100*(e/p-1),100*ord_.get(qt[j],0.)))
        return pd.DataFrame(L,columns='s i g d'.split())
    E=run();k=E.i//672;print('PRIMARY net',wk(E.g-.3,k),'gross',wk(E.g,k)['v'],'x2',wk(E.g-.6,k),'beyond ordinary day',wk(E.g-E.d-.3,k),'coins',E.s.nunique(),'coins positive',(E.groupby('s').g.mean()>.3).sum())
    w=(E.g-.3).groupby(k).sum().nlargest(3).index;q=~k.isin(w);print('without best 3 weeks',wk(E.g[q]-.3,k[q]));y=pd.to_datetime(E.i*900,unit='s').dt.year;print('years',{int(a):(wk(E.g[y==a]-.3,k[y==a])['v'],wk(E.g[y==a]-.3,k[y==a])['se'],int((y==a).sum())) for a in sorted(y.unique())})
    for nm,kw in (('4 usual',dict(th=4.)),('6 usual',dict(th=6.)),('6 h',dict(hold=24)),('3 days',dict(hold=288)),('1 h late',dict(lag=4))):F=run(**kw);print('  neighbour',nm,wk(F.g-.3,F.i//672))
def minutes():
    m=pd.read_parquet(f'{R}/t3/btc1m.parquet');lo=int(m.t.min());p=np.full(int(m.t.max())-lo+1,np.nan);p[m.t.values-lo]=m.c.values;return pd.Series(p).ffill().values,lo
def x3():
    p,lo=minutes();e=pd.read_parquet(f'{R}/r153_news/ev_ai.parquet');e=e[e.ai.notna()].sort_values('i');h0=(60-lo%60)%60;P=p[h0::60];n=len(P);up=np.zeros(n+30);ct=np.zeros(n+30)
    w=np.where(e.alert0,1.,(~e.alert0).sum()*0+6908/1000)   # shown both ways below
    def book(col,wt,cost):
        a=np.zeros(n+30);c=np.zeros(n+30)
        for i,s,q in zip(e.i.values,e[col].values,wt):
            k=int(np.ceil((i+1-h0)/60));a[k:k+24]+=s*q;c[k:k+24]+=q
        pos=np.where(c>0,a/np.maximum(c,1e-9),0)[:n];r=np.r_[np.diff(P)/P[:-1],0.];d=pd.Series(r).pow(2).ewm(halflife=480,min_periods=200).mean().pow(.5).shift(1).values;f=.1/(24*365)**.5/np.maximum(d,1e-4);f=pd.Series(f).where(np.arange(n)%24==0).ffill().fillna(0).values;h=np.clip(pos*f,-1.5,1.5);x=h*r-np.abs(np.diff(h,prepend=0))*cost;day=pd.to_datetime((lo+h0+60*np.arange(n))*60,unit='s').floor('D');s=pd.Series(x).groupby(day).sum();t=pd.Series(np.abs(np.diff(h,prepend=0))).groupby(day).sum();a_,z_=pd.to_datetime((lo+e.i.min())*60,unit='s').floor('D'),pd.to_datetime((lo+e.i.max())*60,unit='s').floor('D');return s[a_:z_],t[a_:z_]
    one=np.ones(len(e))
    for nm,col,wt in (('PRIMARY raw AI vote','ai',one),('with veto','side',one),('keywords','kw',one),('raw, unread events weighted up','ai',w)):
        g,t=book(col,wt,0.);print(nm,'net',sr(book(col,wt,.001)[0]),'gross',sr(g),'x2',sr(book(col,wt,.002)[0])['sr'],'break-even cost a side %.3f%%'%(100*g.sum()/t.sum()),'turnover a year %.0f'%(t.mean()*365))
    y=(e.d1/e.sigma).clip(-4,4);D=pd.DataFrame(dict(x=e.ai,y=y,t=pd.to_datetime((lo+e.i)*60,unit='s'),w=w)).dropna()
    def lk(q,dm=None):
        x,z=q.x.astype(float),q.y
        if dm is not None:x=x-x.groupby(dm).transform('mean');z=z-z.groupby(dm).transform('mean')
        x=x-np.average(x,weights=q.w);z=z-np.average(z,weights=q.w);v=x*z/np.average(x*x,weights=q.w)**.5/np.average(z*z,weights=q.w)**.5;m=np.average(v,weights=q.w);b=(q.w*(v-m)).groupby(q.t.dt.floor('20D')).sum();return round(m,3),round((b**2).sum()**.5/q.w.sum(),3),len(q)
    print('link',lk(D),'within month',lk(D,D.t.dt.to_period('M')),{int(k):lk(q) for k,q in D.groupby(D.t.dt.year)})
globals()[sys.argv[1]]()
