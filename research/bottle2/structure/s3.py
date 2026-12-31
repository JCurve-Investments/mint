"""S3 trends of coins against Bitcoin. usage dev|exam"""
import sys,warnings; warnings.filterwarnings('ignore'); from com import *
D=pd.read_parquet('/tmp/bk/structure/spot1d.parquet'); D['s']=D.s.astype(str); D['b']=D.s.str[:-4]; D['d']=pd.to_datetime(D.t,unit='s').dt.normalize(); D=D[D.d<END].drop_duplicates(['b','d'],keep='last')
STB=set('USDC BUSD TUSD USDP PAX USDS USDSB DAI FDUSD UST USTC EUR GBP AUD TRY BRL RUB UAH NGN BIDR IDRT BKRW BVND SUSD AEUR EURI USD1 XUSD USDE BFUSD PAXG XAUT WBTC WBETH BETH BNSOL WETH BTCST VAI PYUSD ZAR ARS COP MXN PLN RON CZK JPY'.split())
lev=lambda b:any(b.endswith(x) and len(b)>len(x)+1 for x in('UP','DOWN','BULL','BEAR')) and b not in('JUP','SYRUP')
D=D[~D.b.isin(STB)&~D.b.map(lev)]
D=D.sort_values(['b','d']); g=D.groupby('b').d.diff().dt.days; D['ep']=(g>5).groupby(D.b).cumsum(); D['id']=np.where(D.ep>0,D.b+'~'+D.ep.astype(str),D.b)
C=D.pivot(index='d',columns='id',values='c'); V=D.pivot(index='d',columns='id',values='q'); idx=pd.date_range('2018-01-01','2025-06-30'); C0=C.reindex(pd.date_range(C.index[0],END-pd.Timedelta(days=1))).ffill(limit=5); V=V.reindex(C0.index)
BTC=C0.BTC; Rb=BTC.pct_change(); R=C0.pct_change(); L=np.log(C0.div(BTC,axis=0)); r=L.diff()
fu=pd.read_parquet('/tmp/e8/raw/income/funding.parquet'); fu['b']=fu.s.str.replace('USDT','').str.replace(r'^1000+','',regex=True); fu['d']=(pd.to_datetime(fu.t,unit='s')-pd.Timedelta(seconds=60)).dt.normalize(); FU=fu.groupby(['d','b']).f.sum().unstack().reindex(index=C0.index)
FUN=pd.DataFrame({c:(FU[c] if c in FU else np.nan) for c in C0.columns},index=C0.index)
def universe(n=30):
    dv=V.rolling(90,min_periods=60).median(); age=C0.notna().cumsum(); ok=(age>=200)&C0.notna()&dv.notna(); ok['BTC']=False; U=pd.DataFrame(False,index=C0.index,columns=C0.columns); cur=None
    for d in C0.index:
        if cur is None or d.day==1: x=dv.loc[d].where(ok.loc[d]).nlargest(n); cur=list(x.index)
        U.loc[d,cur]=True
    return U&C0.notna()
UC={}
def uni(n):
    if n not in UC: UC[n]=universe(n)
    return UC[n]
sw=r.rolling(60,min_periods=40).std()
def trend(ls,r_=None):
    x=L if r_ is None else r_.cumsum().where(L.notna()); s=sw if r_ is None else r_.rolling(60,min_periods=40).std(); return sum(((x-x.shift(l))/(s*l**.5)).clip(-1,1).fillna(0) for l in ls)/len(ls),s
def book(score,s,U,rel=None,delay=1,cost=1.,coins=None,detail=False):
    """weights set on Mondays' close, filled at the next close; coin leg w, Bitcoin leg -sum(w)"""
    rr=R if rel is None else rel; W=(score/s).where(U&(s>0)); W=W.div(U.sum(axis=1),axis=0)
    if coins is not None: W=W[[c for c in W if c in coins]]
    W=W.where(C0[W.columns].notna()).fillna(0.); mon=W.index.dayofweek==0; W=W.where(pd.Series(mon,W.index),axis=0).ffill().fillna(0).shift(delay).fillna(0.); alive=C0[W.columns].notna().values; W=W.where(alive,0.)
    H=W.shift(1).fillna(0.); wb=-H.sum(axis=1); xs=(H*rr[W.columns].fillna(0)).sum(axis=1)+wb*(Rb if rel is None else 0).__add__(0) if rel is None else (H*rr[W.columns].fillna(0)).sum(axis=1)
    f=FUN[W.columns]; fn=(H*f.where(f.notna(),0.)).sum(axis=1)+(H.clip(upper=0).abs()*(f.isna()*(.10/365))).sum(axis=1)+(H.clip(lower=0)*(f.isna()*(.10/365))*(C0.index>='2020-01-01').reshape(-1,1)).sum(axis=1)*0
    fb=FU.BTC.fillna(.10/365); fb_=np.where(FU.BTC.notna(),wb*fb,wb.clip(upper=0).abs()*.10/365); tc=cost*(.001*W.diff().abs().sum(axis=1)+.0005*(-W.sum(axis=1)).diff().abs()).shift(1).fillna(0)
    p=xs-fn-fb_-tc; gr=H.abs().sum(axis=1)+wb.abs(); v=p.rolling(90,min_periods=60).std().shift(1)*365**.5; k=np.minimum(.10/v,3/gr.replace(0,np.nan)).fillna(0)
    k=k.where(pd.Series(mon,k.index)).ffill().fillna(0); o=(k*p)[idx]
    if detail: return o,dict(gross=float((k*gr)[idx].mean()),turn=float((k*W.diff().abs().sum(axis=1))[idx].sum()/len(idx)*365),fund=float(-(k*(fn+fb_))[idx].mean()*36500),cost=float((k*tc)[idx].mean()*36500),netbtc=float((k*wb)[idx].mean()))
    return o
def xs(l,U):
    m=(L-L.shift(l)).where(U); q=m.rank(axis=1,pct=True); return (q.sub(q.mean(axis=1),axis=0)*2).fillna(0)
A=[c for c in C0 if half(c.split('~')[0])=='A']; Bh=[c for c in C0 if c not in A]
def cells(fn,mode):
    if mode=='dev': return {'dev A <2024':fn(A)[:'2023-12-31']}
    a,b=fn(A),fn(Bh); e=pd.concat([b[:'2023-12-31'],((a+b)/2)['2024':]]); return {'EXAM all':e,'B <2024':b[:'2023-12-31'],'A 2024+':a['2024':],'B 2024+':b['2024':]}
if __name__=='__main__':
    mode=sys.argv[1]; U=uni(30); print('coins ever in the 30:',int(U[idx[0]:].any().sum()),'dead ones among them',int((C0.loc[:,U.any()].iloc[-1].isna()).sum()),'half A',len([c for c in A if U[c].any()]))
    Fm={'S3 primary':dict(ls=(28,84,168)),'28 only':dict(ls=(28,)),'84 only':dict(ls=(84,)),'168 only':dict(ls=(168,)),'15 coins':dict(ls=(28,84,168),n=15),'60 coins':dict(ls=(28,84,168),n=60),'one more day':dict(ls=(28,84,168),delay=2),'no costs (funding kept)':dict(ls=(28,84,168),cost=0.),'double cost':dict(ls=(28,84,168),cost=2.)}
    KEEP={}
    for k,a in Fm.items():
        s,v=trend(a['ls']); fn=lambda co,a=a,s=s,v=v:book(s,v,uni(a.get('n',30)),delay=a.get('delay',1),cost=a.get('cost',1.),coins=co)
        for n,o in cells(fn,mode).items():
            print(f'{k:24s} {n:12s}',desc(o)); 
            if k=='S3 primary': KEEP[n]=o; print('    by year',o.groupby(o.index.year).sum().mul(100).round(1).to_dict(),'\n    weak',cond(o))
    s,v=trend((28,84,168)); print('detail',book(s,v,U,detail=True,coins=A)[1] if mode=='dev' else book(s,v,U,detail=True)[1])
    for l in(28,56):
        X=xs(l,U)
        for n,o in cells(lambda co:book(X,v,U,coins=co),mode).items():
            y=KEEP[n]; m=pd.concat([y,o],axis=1).dropna(); m=m[(m!=0).any(axis=1)]; b=np.polyfit(m.iloc[:,1],m.iloc[:,0],1)[0]; w=m.resample('W').sum(); print(f'cross-section {l} {n}',desc(o)['mean'],desc(o)['sharpe'],'daily link with S3',round(m.corr().iloc[0,1],2),'weekly',round(w.corr().iloc[0,1],2),'S3 left after it',f(blk(m.iloc[:,0]-b*m.iloc[:,1])))
    big=['ETH','SOL','BNB','XRP','ADA','DOGE','LTC','LINK','AVAX','DOT']; T={c:book(s,v,U*0+True if False else (C0.notna()&(C0.notna().cumsum()>=200)),coins=[c]) for c in big}
    w=slice(None,'2023-12-31') if mode=='dev' else slice(None,None); print('single ratios (before 2024)' if mode=='dev' else 'single ratios (all years, partly seen)',{c:f(sharpe(T[c][w][T[c][w]!=0]),2) for c in big if mode=='exam' or c in A})
    # plant: shuffled weekly blocks of ratio moves + drift of random 60-day life; Sharpe .8 a coin
    rng=np.random.default_rng(1); det=[];nul=[]
    for q in range(10):
        n=len(C0); ix=np.concatenate([np.arange(a,min(a+7,n)) for a in rng.permutation(np.arange(0,n,7))])[:n]; z=r.where(r.notna()).values; m=np.where(np.isfinite(z),z,np.nan); sg=np.repeat(rng.choice([-1,1],(n//7+2,z.shape[1])),7,axis=0)[:n]; sh=np.where(np.isfinite(m[ix]),m[ix],0.)*sg; sh=np.where(np.isfinite(z),sh,np.nan)
        for pl in(0,.8):
            st=np.sign(rng.standard_normal((n,z.shape[1]))); fl=rng.random((n,z.shape[1]))<1/60
            for i in range(1,n): st[i]=np.where(fl[i],-st[i-1],st[i-1])
            rel=pd.DataFrame(sh+pl*st*np.nan_to_num(sw.values)/365**.5,C0.index,C0.columns).clip(-.7,.7); s_,v_=trend((28,84,168),rel); o=book(s_,v_,U,rel=np.expm1(rel),coins=A if mode=='dev' else None)
            (det if pl else nul).append(sharpe(o[:'2023-12-31'] if mode=='dev' else o)[0])
    print('shuffled panel sharpe',np.round(np.mean(nul),2),np.round(np.std(nul),2),'planted',np.round(np.mean(det),2),np.round(np.std(det),2))
    if mode=='exam':
        o=book(s,v,U); print('all coins all years',desc(o),'weak',cond(o)); o.to_csv('s3_daily.csv')
