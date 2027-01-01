from lib import *; import pickle
A=pickle.load(open('/tmp/inc_dev.pkl','rb')); B=pickle.load(open('/tmp/inc_open.pkl','rb'))
v=pd.read_csv('/tmp/vix_x.csv',index_col=0,parse_dates=True).iloc[:,0]
# 1 is the clock right later? size of the minute moves around 14:20-14:34 oil, 15:55-16:01 index, by period
for m,h,mi,tz in(('wtiusd',14,22,NY),('bcousd',14,22,NY),('xauusd',13,22,NY),('spxusd',15,53,NY)):
    x=hd.load(m); i=x.index.tz_localize('UTC').tz_convert(tz); r=(1e4*np.log(x.c/x.o)).abs(); k=pd.Series(i.hour*60+i.minute,x.index)-h*60-mi; w=(k>=0)&(k<14)
    for a,z in(('2011','2016'),('2017','2025')): q=r[w&(x.index>=a)&(x.index<str(int(z)+1))]; print(m,a,'|minute move|',q.groupby(k[q.index]).mean().round(1).tolist())
# 2 by group: gross F1, period, VIX the evening before
for g in G:
    for a,z in(('2009','2012-12-31'),('2013','2016-12-31'),('2017','2018-12-31'),('2019','2021-12-31'),('2022','2025-03-21')):
        TT=A if z<'2017' else B; print(g,a,'F1 %.2f (%.2f) n %d'%bp(TT,'F1',[g],a,z),' F2 %.2f (%.2f) n %d'%bp(TT,'F2',[g],a,z))
for nm,TT in(('dev',A),('open',B)):
    for g in G:
        o=[]
        for lo,hi in((0,15),(15,20),(20,28),(28,99)):
            P={m:T[(lambda q:(q>=lo)&(q<hi))(v.shift(1).reindex(T.index,method='ffill'))] for m,T in TT.items()}; o.append('VIX%d-%d %+.1f (%.1f)'%(lo,hi,*bp(P,'F1',[g])[:2]))
        print(nm,g,o)
