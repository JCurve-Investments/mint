"""Test 1: does the payer exist? Engines F1-F3, per decade; older US and other countries."""
import sys; from data import *
def hyst(a):
    h=np.zeros(len(a)); c=0.
    for i,x in enumerate(a):
        if abs(x-c)>.2*max(x,1e-9): c=x
        h[i]=c
    return h
def engines(t,cost=.0005,fee=.001,leg=False):
    r=t.r.fillna(0); ex=r-t.tb; v=r.ewm(halflife=20).std()*252**.5; w=(.10/v).clip(upper=1).fillna(0); w[:60]=0
    w2=w*np.where(t.S>=t.S.rolling(200,min_periods=60).mean(),1.,.5)
    mb=t.b.where(t.b.ne(0)); m=t.b.index<'1962'                                         # monthly bond years: swing from months, x1.22
    mon=t.b[m][t.b[m]!=0]; vm=mon.ewm(halflife=12,min_periods=3).std()*12**.5*1.22; vd=t.b[~m].ewm(halflife=20).std()*252**.5; vd[:60]=np.nan
    vb=pd.concat([vm.reindex(t.index[m]).ffill(),vd]).ffill(); wb=(.10/vb).clip(upper=1).fillna(0)
    def go(x,a): h=pd.Series(hyst(a.values),t.index); H=h.shift(1).fillna(0); return H*x-H*fee*t.gap/365-h.diff().abs().fillna(0)*cost,h
    f1,h1=go(ex,w); f2,h2=go(ex,w2); fb,hb=go(t.b-t.tb,wb); E=pd.DataFrame(dict(F1=f1,F2=f2,F3=.5*f1+.5*fb,bonds=fb)); return (E,pd.DataFrame(dict(F1=h1,F2=h2,bonds=hb))) if leg else E
def monthly(E): return E.groupby(E.index.to_period('M')).sum()
SR=lambda x:x.mean(axis=0)/x.std(axis=0)*12**.5
def err(x,B=24,n=4000,seed=1):
    g=np.random.default_rng(seed); x=np.asarray(x); T=len(x); s=g.integers(0,T,(n,T//B+1)); i=((s[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T])%T; y=x[i]; return (y.mean(1)/y.std(1)*12**.5).std()
if __name__=='__main__':
    t=table(); rows=[]; from scipy.stats import norm
    for lab,c in(('today .05%',.0005),('doubled',.001),('old-time .5%',.005)):
        M=monthly(engines(t,c,.001 if c==.0005 else .002))['1928-04':]
        print('==',lab)
        for k in M:
            a,b=M[k][:'1984-12'],M[k]['1985-01':]; sa,ea,sb,eb=SR(a),err(a),SR(b),err(b); print(f'{k:6s} 1928-84 {sa:.2f} ({ea:.2f}) p {norm.sf(sa/ea):.4f} | swing {a.std()*12**.5*100:.1f}% | points {a.mean()*1200:.1f} || 1985-25 {sb:.2f} ({eb:.2f}) | all {SR(M[k]):.2f} ({err(M[k]):.2f})')
        if c==.0005:
            G=M.groupby(M.index.year//10*10); print(G.apply(SR).round(2).T.to_string()); base=M
    p=monthly((t.r-t.tb).to_frame('x'))['1928-04':].x; print('unsized shares: 1928-84 %.2f (%.2f), 1985- %.2f (%.2f)'%(SR(p[:'1984']),err(p[:'1984']),SR(p['1985':]),err(p['1985':])))
    # older US
    q=shiller()[:'1926-12']; cp=fred('M13002US35620M156NNBR'); r=q.SP500.pct_change()+q.Dividend.shift(1)/12/q.SP500.shift(1)-cp.reindex(q.index).shift(1)/1200; r=r.dropna(); k=np.sqrt(1/1.5)
    print('US 1871-1926 above commercial paper, plain: reward %.2f (%.2f), swing corrected for monthly averages; %s'%(SR(r)*k,err(r)*k,{d:round(SR(x)*k,2) for d,x in r.groupby(r.index.year//10*10)}))
    SRT=dict(GB='IR3TIB01GBM156N',JP='INTGSTJPM193N',DE='IR3TIB01DEM156N',FR='IRSTCI01FRM156N',CA='IR3TIB01CAM156N',IT='INTDSRITM193N',SE='IRSTCI01SEM156N',AU='IR3TIB01AUM156N',CH='IRSTCI01CHM156N'); C={}
    for c,f in SRT.items():
        s=fred(f'SPASTT01{c}M661N'); rf=fred(f); 
        if c=='JP': rf=pd.concat([rf,fred('IR3TIB01JPM156N')[rf.index[-1]+pd.Timedelta('1D'):]])
        if c=='IT': rf=pd.concat([rf[:'1978-09'],fred('IR3TIB01ITM156N')])
        rf=rf.reindex(s.index).ffill(limit=3).shift(1); dv=pd.Series(np.where(s.index<'1985',{'GB':4.5}.get(c,3.),{'GB':4.,'JP':1.}.get(c,2.5)),s.index); C[c]=(s.pct_change()+(dv-rf)/1200).dropna()
    D=pd.DataFrame(C); o=pd.DataFrame({c:{'from':str(x.index[0])[:7],'to1984':SR(x[:'1984'])*k,'1985on':SR(x['1985':])*k,'all':SR(x)*k} for c,x in C.items()}).T; print(o.to_string()); print('mean of nine',(o[['to1984','1985on','all']].astype(float).mean()).round(2).to_dict())
    w=D.mean(axis=1); 
    for a,b in(('1960','1984'),('1985','2025-06'),('1960','2025-06')): print('equal basket of nine',a,b,'%.2f (%.2f)'%(SR(w[a:b])*k,err(w[a:b])*k))
    print('corr of F1 with US months, and losses, % on a 10% engine:'); E=engines(t)
    for n,(a,b) in dict(crash29=('1929-09-04','1929-11-13'),y1929_32=('1929-09-04','1932-07-08'),y1937_38=('1937-03-08','1938-03-31'),y1940_42=('1939-10-26','1942-04-28'),y1968_70=('1968-12-02','1970-05-26'),y1973_74=('1973-01-12','1974-10-03'),y1980_82=('1980-12-01','1982-08-12'),oct87=('1987-10-05','1987-10-19'),y2000_02=('2000-03-27','2002-10-09'),y2007_09=('2007-10-10','2009-03-09'),mar20=('2020-02-20','2020-03-23'),y2022=('2022-01-04','2022-10-12')).items(): print(f'  {n:9s}',(100*E[a:b].sum()).round(1).to_dict(),'index %.0f%%'%(100*((1+t.r[a:b]).prod()-1)))
    w=(1+E).cumprod(); print('worst fall of each engine (above bills):',(100*(1-w/w.cummax()).max()).round(1).to_dict()); print('average size',engines(t,leg=True)[1].mean().round(2).to_dict())
