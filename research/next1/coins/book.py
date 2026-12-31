import sys; from coins import *

L,R=pickle.load(open('/tmp/bk/coins_r.pkl','rb'))
I=P.index; V6=V  # daily volume tells trading
fund=pd.read_parquet('/tmp/refraw/e8/raw/mind/funding.parquet') if os.path.exists('/tmp/refraw/e8/raw/mind/funding.parquet') else None
W={};RR={};VV={}
for k,x in R.items():
    if x is None: continue
    act=V[k].reindex(x.index.normalize()+pd.Timedelta('1D')).fillna(0).values>0   # coin trades that day
    chg=(x.r.values!=0); stale=pd.Series(~chg,index=x.index).rolling(4).sum().eq(4).values|~act
    r=x.r.where(~stale,0.).copy(); re=np.r_[False,stale[:-1]]&~stale; jump=re&(x.r.abs().values>.25); r[jump]=0.
    w=x.w.where(~stale,0.).copy()
    if x.index[-1]<pd.Timestamp('2025-06-25'): r.iloc[-1]=-.30
    W[k]=w;RR[k]=r;VV[k]=x.v
W=pd.DataFrame(W).reindex(I).fillna(0);RR=pd.DataFrame(RR).reindex(I).fillna(0);VV=pd.DataFrame(VV).reindex(I).fillna(0)
ms=sorted(L); t0=next(t for t in ms if len(L[t])>=10); J=I[I>=t0]
rf=pd.read_csv('/tmp/ext/dtb3.csv'); rf.index=pd.to_datetime(rf.iloc[:,0]); rf=pd.to_numeric(rf.iloc[:,1],errors='coerce').reindex(pd.date_range('2017-01-01','2025-06-30')).ffill().bfill()/100
rfd=rf.reindex(J.normalize()).values/1460
def book(n,cost=1.):
    # slots 1/n; a coin leaving the list keeps its position until its own book closes it
    ok=pd.DataFrame(False,index=J,columns=W.columns)
    for i,t in enumerate(ms):
        if t<t0: continue
        e=ms[i+1] if i+1<len(ms) else J[-1]+pd.Timedelta('1h'); ok.loc[(J>=t)&(J<e),[k for k in L[t][:n] if k in W]]=True
    w=W.loc[J].values; o=ok.values; h=np.zeros_like(w); last=np.zeros(w.shape[1])
    for i in range(len(J)): last=np.where(o[i],w[i],np.minimum(last,w[i])); h[i]=last
    dw=np.abs(np.diff(h,axis=0,prepend=0)); vv=VV.loc[J].values
    g=(h*RR.loc[J].values).sum(1)/n; c=(dw*(.0010+.02*vv)*cost).sum(1)/n
    return g-c+(1-h.sum(1)/n)*rfd, h
def btc():
    r=engines_btc.reindex(J).values; return r
from importlib import import_module
import csv
b=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv'); print(b.columns.tolist(),b.iloc[0].tolist()) if '-v' in sys.argv else None
cb=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv'); cb.columns=[c.lower() for c in cb.columns]; tc=cb.columns[0]
ti=pd.to_datetime(cb[tc],unit='s') if pd.api.types.is_numeric_dtype(cb[tc]) else pd.to_datetime(cb[tc]).dt.tz_localize(None)
pb=pd.Series(cb['close'].values,ti+pd.Timedelta('1h')); pb=pb[~pb.index.duplicated()].sort_index().reindex(pd.date_range('2016-10-01',I[-1],freq='h')).ffill(); pb=pb[pb.index.hour%6==0]
n=(len(pb)-1)//4*4; pb=pb.iloc[:n+1]; wb,vb=weights(dict(asset='btc',p=pb.values)); wb=pd.Series(wb['E1'],pb.index[:-1]); rb=pb.pct_change().shift(-1).iloc[:-1]; vb=pd.Series(vb,pb.index[:-1])
B=(wb*rb-wb.diff().abs().fillna(0)*(.0008+.02*vb)).reindex(J).fillna(0).values+(1-wb.reindex(J).fillna(0).values)*rfd
def d(x): return pd.Series(x,J).groupby(J.normalize()).apply(lambda z:np.prod(1+z)-1)
D={'C0 Bitcoin':d(B)}; H={}
for n_ in (10,5,20): x,H[n_]=book(n_); D[f'coins{n_}']=d(x)
D['coins10 double cost']=d(book(10,2.)[0]); D['BTC hold']=d(rb.reindex(J).fillna(0).values)
F=pd.DataFrame(D); rfD=d(rfd)
gd=pd.read_csv('../../bottle2/base_gold.csv',index_col=0,parse_dates=True); gd=gd['e1'].reindex(F.index).fillna(0)
F['C1 half']=.5*F['C0 Bitcoin']+.5*F.coins10; F['25%']=.75*F['C0 Bitcoin']+.25*F.coins10; F['half5']=.5*F['C0 Bitcoin']+.5*F.coins5; F['half20']=.5*F['C0 Bitcoin']+.5*F.coins20
F.to_csv('coins_daily.csv')
def st(x):
    e=x-rfD; c=(1+x).cumprod(); dd=c/c.cummax()-1; y=len(x)/365.25; return [100*(c.iloc[-1]**(1/y)-1),-100*dd.min(),100*e.std()*365.25**.5,e.mean()/e.std()*365.25**.5]
print('from',t0.date(),'coins held names',[k for k in W if H[10][:,W.columns.get_loc(k)].max()>0].__len__())
for w0,w1 in ((t0,'2025-06-30'),(t0,'2021-12-31'),('2022-01-01','2025-06-30')):
    X=F.loc[w0:w1]; print('\n',w0,w1); print(pd.DataFrame({k:st(X[k]) for k in X},index=['ret','fall','swing','ratio']).T.round(2).to_string())
def cmp(a,b0,X):
    ea=X[a] if isinstance(a,str) else a; eb=X[b0] if isinstance(b0,str) else b0; r=rfD.reindex(ea.index); ea,eb=ea-r,eb-r; z=ea*(eb.std()/ea.std())-eb
    m=z.mean()*36525; k=np.arange(len(z))//91; q=z.groupby(k).mean(); return m,q.std()/len(q)**.5*36525
rng=lambda w0,w1:F.loc[w0:w1]
for a in ('C1 half','25%','half5','half20','coins10'):
    print(a,'less C0 at equal swing',[tuple(np.round(cmp(a,'C0 Bitcoin',rng(*w)),2)) for w in ((t0,'2025-06-30'),(t0,'2021-12-31'),('2022-01-01','2025-06-30'))],end='  | inside MINT ')
    print([tuple(np.round(cmp(.5*rng(*w)[a]+.5*gd.loc[w[0]:w[1]],.5*rng(*w)['C0 Bitcoin']+.5*gd.loc[w[0]:w[1]],rng(*w)),2)) for w in ((t0,'2025-06-30'),(t0,'2021-12-31'),('2022-01-01','2025-06-30'))])
print('link',F[['C0 Bitcoin','coins10']].corr().iloc[0,1].round(2)); print((F.groupby(F.index.year).apply(lambda x:(1+x).prod()-1)*100).round(1).to_string())
c=(1+F).cumprod()
for k in ('C0 Bitcoin','C1 half','coins10'): u=(c[k]<c[k].cummax()); g=(~u).cumsum(); print(k,'longest under water months',round(u.groupby(g).sum().max()/30.4,1))
contrib=pd.Series((H[10]*RR.loc[J].values).sum(0)/10*100,W.columns).sort_values(); print('sum of pay by coin, best',contrib.tail(8).round(1).to_dict(),'worst',contrib.head(5).round(1).to_dict())
bb=pd.read_csv('../../bottle2/base_btc.csv',index_col=0,parse_dates=True).e1.reindex(F.index); print('check against filed Bitcoin half: link',F['C0 Bitcoin'].corr(bb).round(3),'yearly mean',round(bb.mean()*36525,1),round(F['C0 Bitcoin'].mean()*36525,1))
