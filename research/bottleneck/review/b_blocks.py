from own import *
for w in 'bef':
    P=load(w);rho,z,t,M=pool(P,skip=0 if w=='b' else 1,ret=True);t=pd.DatetimeIndex(t);print(w,rho,len(z),{f:boot(z,t,f) for f in 'MQY'})
    print('  years+',pd.Series(z).groupby(t.year).mean().gt(0).agg(['sum','count']).tolist(), 'halves by time',z[t<t.sort_values()[len(t)//2]].mean(),z[t>=t.sort_values()[len(t)//2]].mean())
F=load('f')
c=lambda n,s,**k:(lambda q:print(n,round(q[0],4),len(q[1]),'M',boot(q[1],q[2],'M'),'Q',boot(q[1],q[2],'Q'),'Y',boot(q[1],q[2],'Y')))(pool(s,ret=True,**k))
c('f pre2007',F,sel=lambda t:np.asarray(t<'2007-01-01'));c('f post2007',F,sel=lambda t:np.asarray(t>='2007-01-01'))
c('f real fresh (EFA/DBA/DBB/USO covered cut to pre2007)',{s:(l,t,np.asarray(k&(t<'2007-01-01')) if s not in('SIF',) else k) for s,(l,t,k) in F.items()})
c('f no GSPC dup',{s:v for s,v in F.items() if s!='ESF'})
c('f no SI HG',{s:v for s,v in F.items() if s not in('SIF','HGF')})
for sk in(0,1,2,3,5):print('f skip',sk,round(pool(F,skip=sk),4),'e',round(pool(load('e'),skip=sk),4),'b',round(pool(load('b'),skip=sk),4))
print('groups',{g:round(pool({s:F[s] for s in S.split()}),4) for g,S in dict(index='ESF NQF GSPC N225 FTSE GDAXI HSI AXJO',fx='6EF 6JF 6BF 6AF',bond='ZNF ZBF',energy='CLF HOF NGF',metal='SIF HGF',ag='ZCF ZSF ZWF KCF SBF CTF LEF').items()})
# correlation month sums e vs f same dates
a=pool(F,ret=True);b=pool(load('e'),ret=True);d=pool(load('b'),skip=0,ret=True);m=lambda q:pd.Series(q[1]).groupby(pd.DatetimeIndex(q[2]).strftime('%Y%m')).mean()
print(pd.DataFrame(dict(f=m(a),e=m(b),b=m(d))).corr().round(2).values.tolist())
print('month autocorr',{n:[round(m(q).autocorr(i),3) for i in(1,2,3)] for n,q in dict(f=a,e=b,b=d).items()})
