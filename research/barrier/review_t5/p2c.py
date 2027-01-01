from core import *
p=price(); s=obm('supply_btc'); S=obm('spent_value_ge365d_btc'); W=zlog(S,s); Y=zlog(obm('spent_value_lt155d_btc'),s); lp=np.log(p); y=lp.shift(-5)-lp; C=[lp.diff(30),Y.shift(1)]
f=lambda n,x,w:print(n,w[0],{k:round(float(v),3) for k,v in test(x.shift(1),y,C,*w,B=500,step=1).items()})
f('without 2013',W,('2014-01-01','2018-12-31'))
med=S.rolling(365).median()
for k in(1,5,10,20,40):
    big=(S/s).loc['2018-12':'2025-06'].nlargest(k).index; x=S.copy(); x[big]=med[big]; f(f'{k} biggest days of Dec 2018-Jun 2025 set to median',zlog(x,s),E2_)
for k in(5,20):
    big=(S/s).loc['2013':'2018'].nlargest(k).index; x=S.copy(); x[big]=med[big]; f(f'{k} biggest of 2013-18',zlog(x,s),E1_)
