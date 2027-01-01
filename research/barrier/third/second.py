from data import *; from t1 import SR,err,monthly,engines
K=np.sqrt(1/1.5)
def G(y,s,mat=10):
    """monthly yields y and short rate s, in % -> excess return of form G, always-held twin, holding"""
    y=y/100; s=(s/100).reindex(y.index).ffill(limit=3); r=bondret(y,mat,1/12)-s.shift(1)/12; v=r.ewm(halflife=12,min_periods=6).std()*12**.5*1.22; w=(.10/v).clip(upper=1).shift(2)
    on=((y-s)>=.01).astype(float).where(s.notna()).shift(2); h=(w*on); a=lambda h:(h*r-h*.001/12-h.diff().abs()*.0005)[h.notna()&r.notna()]; return a(h),a(w.where(on.notna())),on
SH=dict(GB='IR3TIB01GBM156N',DE='IR3TIB01DEM156N',FR='IRSTCI01FRM156N',CA='IR3TIB01CAM156N',BE='IR3TIB01BEM156N',CH='IRSTCI01CHM156N',AU='IR3TIB01AUM156N',IT='IR3TIB01ITM156N',SE='IR3TIB01SEM156N',JP='IRSTCI01JPM156N')
if __name__=='__main__':
    g={};a={}
    for c,f in SH.items(): g[c],a[c],on=G(fred(f'IRLTLT01{c}M156N'),fred(f)); print(c,str(g[c].index[0])[:7],'on %.0f%%'%(100*on.mean()),'G %.2f always %.2f | G to 1984 %.2f, 1985-2012 %.2f, 2013 on %.2f'%tuple(K*SR(x) for x in(g[c],a[c],g[c][:'1984'],g[c]['1985':'2012'],g[c]['2013':])))
    w=pd.DataFrame(g).mean(axis=1); v=pd.DataFrame(a).mean(axis=1)
    for p,q in(('1957','2025-06'),('1957','1984'),('1985','2012'),('2013','2025-06')): print('BASKET',p,q,'G %.2f (%.2f) | always held %.2f (%.2f)'%(K*SR(w[p:q]),K*err(w[p:q]),K*SR(v[p:q]),K*err(v[p:q])))
    y=pd.concat([fred('LTGOVTBD')[:'1953-03'],fred('GS10')]); s=pd.concat([fred('M1329AUSM193NNBR')[:'1933-12'],fred('TB3MS')]); u,ua,on=G(y,s)
    for p,q in(('1928','1984'),('1985','2025-06')): print('US (seen)',p,q,'G %.2f (%.2f), always %.2f, on %.0f%%'%(K*SR(u[p:q]),K*err(u[p:q]),K*SR(ua[p:q]),100*on[p:q].mean()))
    print('US G in share falls, %:',{n:round(100*u[p:q].sum(),1) for n,(p,q) in dict(y29_32=('1929-09','1932-07'),y37_38=('1937-03','1938-03'),y68_70=('1968-12','1970-05'),y73_74=('1973-01','1974-10'),y80_82=('1980-12','1982-08'),y00_02=('2000-04','2002-10'),y07_09=('2007-10','2009-03'),mar20=('2020-02','2020-03'),y22=('2022-01','2022-10')).items()})
    u.to_csv('/home/user/mint/research/barrier/third/us_G_monthly.csv')
