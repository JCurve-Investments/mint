import sys,time;sys.path[:0]=['/tmp/e8/review3','/home/user/wt/e8/research/bottleneck']
from tests import *
import base,tests
t0=time.time()

from own import boot
l=np.log(yh('GLD').open);x=x1();c=np.log(yh('GLD').adj)
print('N1 blocks',{L:(lambda r:(r['rho'],r['se'],r['p']))(block_rho(x,gld_next(x.index),x.index,L=L)) for L in(20,60,120,250)},'yearly',(lambda r:(r['se'],r['p']))(block_rho(x,gld_next(x.index),x.index,groups=x.index.year.values)))
for sk in(1,2,3,5):print('N1 skip',sk,rho(x.values,(l.shift(-5-sk)-l.shift(-sk)).reindex(x.index).values)[0])
def nr(sk,K=5,drop=None):
    X,Y,T=[],[],[]
    for f,m in(("SIL","SLV"),("XOP","USO"),("COPX","CPER"),("HUI","GCF")):
        if m==drop:continue
        a=yh(m);q=np.log(a.adj).diff();e=beta_resid(np.log(yh(f).adj).diff().reindex(q.index),q);x=(e/e.rolling(250,min_periods=60).std().shift(1)).clip(-4,4).rolling(K).mean();v=q.ewm(halflife=20).std();o=np.log(a.open);l=np.log(a.adj);s=l if m=='GCF' else o;y=(s.shift(-5-sk)-s.shift(-sk))/v;k=np.isfinite(x)&np.isfinite(y)&(y.abs()<15)&((x.index<'2007') if m=='GCF' else True);n=k.sum();X.append(st.rankdata(x[k])/n-.5);Y.append(st.rankdata(y[k])/n-.5);T.append(x.index[k].values)
    return np.concatenate(X)*np.concatenate(Y)*12,np.concatenate(T)
for sk in(1,2,3):
    for d in(None,'GCF','USO'):z,t=nr(sk,drop=d);print('N1r skip',sk,'drop',d,{f:boot(z,t,f) for f in 'MQY'})
for K in(1,3,10,20):z,t=nr(1,K);print('N1r clue window',K,boot(z,t,'M'))
C=clues('btc');p=btc_day();X=C.reindex(p.index,method='ffill',limit=4);cc=X.rolling(5).sum();zz=((cc-cc.shift(5).rolling(250,min_periods=60).mean())/cc.shift(5).rolling(250,min_periods=60).std()).clip(-4,4);on=p>p.shift(30)
print('N8 train rows nonzero share & std in training',{k:(str(zz[k].first_valid_index())[:10],round(float((zz[k].fillna(0)[on&(zz.index<'2021-06-11')]!=0).mean()),2),round(float(zz[k].fillna(0)[on&(zz.index<'2021-06-11')].std()),3)) for k in zz});print('N8 train n',int((on&(p.index<'2021-06-11')).sum()))
C=clues('gold');print('N7 first',{k:str(C[k].first_valid_index())[:10] for k in C})
c5=yh('CPER');print('CPER vol med',c5.volume['2012':'2016'].median(),'open==close',(c5.open==c5.close).mean())
