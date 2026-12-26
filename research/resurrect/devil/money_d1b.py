from money_d1 import *
import io,contextlib
def series(z,mn=20,cost=.0005,start='1990-01-01'):
    z=z[z.c>0]; P=lambda q:z.assign(q=q).pivot_table(index='date',columns='m',values='q',aggfunc='last'); C=P(z.adj); Op=P(np.where(z.o>0,z.o,z.c)*z.adj/z.c); keep=C.notna().sum(axis=1)>=mn; C,Op=C[keep],Op[keep]; l=np.log(C); r=l.diff().clip(-.5,.5); s=r.rolling(60,min_periods=40).std(); f=(l-l.shift(5))/(s*5**.5); ma=C.rolling(200).mean(); up=(C>ma)&f.notna(); sig=(up&(f<-1)).values; age=np.full(sig.shape[1],99); w=np.zeros(sig.shape)
    for t in range(len(sig)): age=np.where(sig[t],0,age+1); w[t]=age<5
    n=(ma.notna()&f.notna()).sum(axis=1).clip(lower=mn).values; ret=(Op.shift(-2)/Op.shift(-1)-1).clip(-.5,.5).fillna(0).values; U=up.values*1.; d=lambda a:np.abs(np.diff(a,axis=0,prepend=0)).sum(1); k=C.index>=start
    return pd.Series(((w*ret).sum(1)-cost*d(w))/n,C.index)[k],pd.Series(((U*ret).sum(1)-cost*d(U))/n,C.index)[k]
def er(b,x):
    b,x=b.values,x.values; g=lambda B,X:25200*(X.mean(-1)/X.std(-1)*b.std()-B.mean(-1)); n=len(b); L=63; st=rng.integers(0,n-L,(1500,n//L)); i=(st[:,:,None]+np.arange(L)).reshape(1500,-1); z=25200*b.std()*(x[i].mean(1)/x[i].std(1)-b[i].mean(1)/b[i].std(1)); return [round(float(g(b,x)),2),round(float(z.std()),2),'sharpes',round(float(b.mean()/b.std()*252**.5),2),round(float(x.mean()/x.std()*252**.5),2)]
x,b=series(S); O={}
c=b*x.std()/b.std(); O['D1 at the risk of the dip book (3.8%)']={p:er(c[z],x[z]) for p,z in dict(all=slice(None),to1998=slice(None,'1998'),y1999_2017=slice('1999','2017'),since2018=slice('2018',None)).items()}
print('=====',json.dumps(O,indent=0)); print(sorted(y[y.kind!='share'].m.unique()))
tb=pd.read_csv('/tmp/e8/raw/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; tb=pd.to_numeric(tb,errors='coerce').dropna(); tb=(tb[tb.index<'2025-07-01']/25200)
def ex(z,mn=20,start='1990-01-01',cost=.0005):
    x,b=series(z,mn,cost,start); g=z[z.c>0]; C=g.pivot_table(index='date',columns='m',values='adj',aggfunc='last'); C=C[C.notna().sum(axis=1)>=mn]
    l=np.log(C); r=l.diff().clip(-.5,.5); s=r.rolling(60,min_periods=40).std(); f=(l-l.shift(5))/(s*5**.5); ma=C.rolling(200).mean(); up=(C>ma)&f.notna(); sig=(up&(f<-1)).astype(int); w=sig.rolling(5,min_periods=1).max(); n=(ma.notna()&f.notna()).sum(axis=1).clip(lower=mn); t=tb.reindex(C.index,method='ffill').fillna(0)
    return (x-(w.sum(axis=1)/n*t).reindex(x.index)),(b-(up.sum(axis=1)/n*t).reindex(b.index))
O={}
E_=[m for m in y[y.kind!='share'].m.unique() if m[0]!='^' and '=' not in m]
for nm,z,mn,st in (('189 shares',S,20,'1990-01-01'),('43 or so funds (no dead-firm problem)',y[y.m.isin(E_)],5,'2001-01-01')):
    x,b=ex(z,mn,st); c=b*x.std()/b.std(); O[nm+', above T-bills, equal risk']={p:er(c[q],x[q]) for p,q in dict(all=slice(None),since2018=slice('2018',None),y1999_2017=slice('1999','2017')).items()}; O[nm+' plain']=run(z,start=st,mn=mn)
print('+++++',json.dumps(O,default=str))
