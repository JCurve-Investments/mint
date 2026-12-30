from spec import *; import real,time
W=real.btc(); w,V=weights(W)
from rules5 import btc5,REAL,gold5b,gold3,calendar,RD,run,eng; calendar(RD); run.DT=len(RD)
a,_=btc5(REAL,{}); n=min(len(a),len(w['E1'])); print('Bitcoin half: largest difference of size from E1',abs(a[:n]-w['E1'][:n]).max())
r,l=one(W,w['E1'],V); d=W['days']; 
for s in('2015-10-01','2020-01-01'): i=d>=s; print(s,'E1 Bitcoin',round(cagr(r[i],365),1),round(fall(r[i]),1))
G=real.gld(); t=time.time(); wg,vg=weights(G); r,l=one(G,wg['E1'],vg); d=G['days']
for s in('2006-01-01','2015-10-01','2020-01-01'): i=(d>=s); print(s,'E1 gold',round(cagr(r[i],252),1),round(fall(r[i]),1))
g=gold5b(REAL,{},gold3(REAL,True,brake=.15))[0]; z=pd.Series(wg['E1'],d).reindex(eng.DAYS,method='ffill'); print('gold size: mean difference',np.abs(z.values[60:]-g[60:len(z)]).mean(),z.mean(),g.mean())
