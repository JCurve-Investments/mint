from opt import *
rf=fred('DTB3')/100
P={'QQQ':'VXNCLS','IWM':'RVXCLS','DIA':'VXDCLS','EEM':'VXEEMCLS','EWZ':'VXEWZCLS','FXI':'VXFXICLS','XLE':'VXXLECLS','USO':'OVXCLS','SLV':'VXSLVCLS','GDX':'VXGDXCLS','AAPL':'VXAPLCLS','AMZN':'VXAZNCLS','GS':'VXGSCLS','IBM':'VXIBMCLS'}
def one(m,vs,start=None,end=None,**kw):
    p=px(m); v=fred(vs)/100; d=p.join(v.rename('v'),how='inner').dropna()
    if start: d=d[start:]
    if end: d=d[:end]
    r=rf.reindex(d.index,method='ffill').values
    q=np.full(len(d),.02) if m=='^GSPC' else np.clip((np.log(p.adj/p.c).diff(252)).reindex(d.index).shift(1).fillna(0).values,0,.08)
    if m not in('^GSPC','QQQ','IWM','DIA') and 'costv' not in kw: kw=dict(kw,costv=.01)
    x,ml,pr=book(d.c.values,d.v.values,r,q,**kw)
    a=d.adj.pct_change().fillna(0).values-r/252+(.02/252 if m=='^GSPC' else 0)
    o=pd.DataFrame({'x':x,'m0':a,'m1':np.r_[0,a[:-1]]},d.index).iloc[22:]; o.attrs['ml']=float(np.median(ml)); o.attrs['pr']=float(np.median(pr)); return o
def rep(o,blk=91*252//365):
    z=o[['x','m0','m1']].values; b=betas(z); s=resid_sr(z,252)
    return dict(start=str(o.index[0].date()),end=str(o.index[-1].date()),mean=o.x.mean()*25200,sd=o.x.std()*np.sqrt(252)*100,sr=sr(o.x,252),beta=float(b[1]+b[2]),resid_sr=s,se=blockse(lambda q:resid_sr(q,252),z,blk),alpha_at10=s*10,market_sr=sr(o.m0,252),worst_month=float(o.x.resample('ME').sum().min()*100),dd=dd(o.x/o.x.std()/np.sqrt(252)*.10))
if __name__=='__main__':
    import sys; res={}
    S=one('^GSPC','VIXCLS'); res['SPX 1990-2025']=rep(S)
    for a,b in(('1990','2006'),('2007','2012'),('2013','2025')): res[f'SPX {a}-{b}']=rep(S[a:b])
    x87=one('^GSPC','VXOCLS',end='1989-12-31'); res['SPX VXO 1986-89 unused']=rep(x87); res['Oct 1987 sum % of max loss money']=float(x87.x['1987-10'].sum()*100)
    N=one('^GSPC','VIXCLS',naked=True,zs=0.); mm=(1+N.x+rf.reindex(N.index).ffill()/252)['1990':]
    y=len(mm)/252; res['validation ATM put sold, 1990-2018 excess mean, sd, sr, beta, dd']=[N.x[:'2018'].mean()*25200,N.x[:'2018'].std()*np.sqrt(252)*100,sr(N.x[:'2018'],252),rep(N[:'2018'])['beta'],dd(N.x+rf.reindex(N.index).ffill()/252)]
    pool={}
    for m,v in P.items():
        o=one(m,v); res[m]=rep(o); pool[m]=o
    def poolrep(pool,lab,a=None,b=None):
        "equal risk by own full-sample swing of residual inputs; past-252-day swing used for sizing"
        X={};M0={};M1={}
        for m,o in pool.items():
            s=o.x.rolling(252,min_periods=126).std().shift(1); s=s.clip(lower=.25*s.median()); X[m]=o.x/s
            ms=o.m0.rolling(252,min_periods=126).std().shift(1); 
            bb=betas(o[['x','m0','m1']].values); X[m]=X[m]; M0[m]=o.m0/ms; M1[m]=o.m1/ms
        X=pd.DataFrame(X);n=X.notna().sum(axis=1); f=lambda D:(pd.DataFrame(D).mean(axis=1))
        g=px('^GSPC').adj.pct_change(); q=pd.DataFrame({'x':X.mean(axis=1),'m0':f(M0),'m1':f(M1)}).dropna(); q=q[a:b]; res[lab]=rep(q); return q
    pq=poolrep(pool,'POOL (main, unused markets)'); poolrep(pool,'POOL to 2012',None,'2012'); poolrep(pool,'POOL 2013 on','2013'); poolrep(pool,'POOL 2019 on','2019')
    poolrep({k:pool[k] for k in('QQQ','IWM','DIA')},'pool US indexes'); poolrep({k:v for k,v in pool.items() if k not in('QQQ','IWM','DIA')},'pool others')
    nb={}
    for lab,kw in {'b.15':dict(b=.15),'b.30':dict(b=.30),'short0':dict(zs=0.),'short1':dict(zs=1.),'long1.5':dict(zl=1.5),'long3':dict(zl=3.),'costx2':dict(dbl=1),'index 1 point cheaper':dict(dear=-.01)}.items():
        dbl=kw.pop('dbl',0); pl={}
        for m,v in list(P.items()):
            k=dict(kw); 
            if dbl: k.update(costv=.008 if m in('QQQ','IWM','DIA') else .02,costn=.00006)
            pl[m]=one(m,v,**k)
        poolrep(pl,'tmp'); r=res.pop('tmp'); k=dict(kw); 
        if dbl:k.update(costv=.008,costn=.00006)
        s=rep(one('^GSPC','VIXCLS',**k)); nb[lab]=dict(pool=[r['resid_sr'],r['se']],spx=[s['resid_sr'],s['se']],spx_sr=s['sr'])
    res['neighbours']=nb
    ev={}
    for nm,a,b in(('1998 Aug-Oct','1998-08','1998-10'),('2007 Aug','2007-08','2007-08'),('2008','2008-01','2008-12'),('2018 Feb','2018-02','2018-02'),('2020 Feb-Mar','2020-02','2020-03'),('2022','2022-01','2022-12'),('2025 Apr','2025-04','2025-04')):
        ev[nm]=[float(S.x[a:b].sum()/S.x.std()/np.sqrt(252)*10), float(pq.x[a:b].sum()/pq.x.std()/np.sqrt(252)*10)]
    res['events at 10% swing [SPX, pool]']=ev; ev87=float(x87.x['1987-10'].sum()/S.x.std()/np.sqrt(252)*10); res['Oct 1987 at 10% swing']=ev87
    res['typical max loss per index']=[S.attrs.get('ml'),S.attrs.get('pr')]
    json.dump(res,open(OUT+'t1.json','w'),indent=1,default=float); S.x.to_csv(OUT+'t1_spx.csv'); pq.x.to_csv(OUT+'t1_pool.csv')
    for k,v in res.items():
        print(k,{a:(round(b,2) if isinstance(b,float) else b) for a,b in v.items()} if isinstance(v,dict) and k!='neighbours' else v)
