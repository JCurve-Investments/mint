import pandas as pd,numpy as np; from t1 import m
def G(y):
    a=y.adj/y.c; cc=np.log(y.adj/y.adj.shift()); on=np.log(y.o*a/y.adj.shift()); oc=np.log(y.c/y.o)
    r=pd.DataFrame(dict(cc=cc,on1=on.shift(-1),oc1=oc.shift(-1),on=on,oc=oc,sd=cc.rolling(60).std())); r=r[(y.o>0)&(y.o.shift(-1)>0)]
    r['rev']=-np.sign(r.cc)*r.on1; r['rev2']=-np.sign(r.cc)*r.oc1; r['gap']=np.sign(r.on)*r.oc; r['z']=r.cc/r.sd.shift(); return r.replace([np.inf,-np.inf],np.nan).dropna()
LEV='SPY MDY XLF XLE XLK SOXX SMH GDXJ FXI EWZ TLT KRE XBI XHB VNQ OIH XOP EWJ'.split(); NO='EWA EWC EWG EWH EWL EWP EWS EWU EWW EZA'.split()
def panel(R,c='rev',sel=lambda r:slice(None)):
    X=pd.DataFrame({k:(r[c]/r.sd*.01)[sel(r)] for k,r in R.items()}); return X.mean(axis=1).dropna()
if __name__=='__main__':
    Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); Y['date']=pd.to_datetime(Y.date).astype('datetime64[ns]'); Y=Y[Y.date<'2025-07-01']; P={k:x.set_index('date').sort_index() for k,x in Y[Y.m.isin(LEV+NO+['GLD','GC=F','SI=F'])].groupby('m')}
    g=G(P['GLD']); print('G2 MAIN GLD n',len(g),'night against the day',m(g.rev),'link of day and night %.3f'%g.cc.corr(g.on1),'cost 4 bp | next day',m(g.rev2),'| gap kept',m(g.gap))
    for a,b in (('2004','2008'),('2009','2013'),('2014','2019'),('2020','2025')): q=g[a:b]; print('  ',a,b,m(q.rev),m(q.rev2),m(q.gap))
    print('  by size of day in swings, night against:',{k:(len(q),m(q.rev)) for k,q in g.groupby(pd.cut(g.z.abs(),[0,.5,1,1.5,2,20]))})
    R={k:G(P[k]) for k in LEV+NO}
    for n,ks,a,b in (('leveraged since 2009',LEV,'2009','2025'),(' 2009-15',LEV,'2009','2015'),(' 2016-25',LEV,'2016','2025'),('same funds before mid 2006',LEV,'1998','2006-06'),('no big leveraged funds, since 2009',NO,'2009','2025'),(' the same before mid 2006',NO,'1998','2006-06')):
        Z={k:R[k][a:b] for k in ks if len(R[k][a:b])>100}; print(n,len(Z),'bp at 1% daily swing: night',m(panel(Z)),'next day',m(panel(Z,'rev2')),'gap kept',m(panel(Z,'gap')),'| big days over 1.5 swings: night',m(panel(Z,'rev',lambda r:r.z.abs()>1.5)),'day',m(panel(Z,'rev2',lambda r:r.z.abs()>1.5)))
