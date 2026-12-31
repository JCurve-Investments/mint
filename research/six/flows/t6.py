from t4 import *
o,A=b.o,pd.date_range('2023-04-01','2025-06-29'); even=lambda i:~odd(i)
def T(days,H=960):
    p=pd.Series(at(o,days,H),days); q=pd.Series(at(o,days,H-5),days); x=np.log(q/p.shift()); y=np.log(pd.Series(at(o,days,H+60)/at(o,days,H+1),days)); r=pd.DataFrame(dict(x=x,y=y,g=-np.sign(x)*y,big=x.abs()>x.rolling(60,min_periods=40).std().shift())); return r.dropna()
def an(g,c,per): n=g-c; return 'net %.1f points a year, Sharpe %.2f'%(100*n.sum()/per,n.mean()/n.std()*(len(n)/per)**.5)
r=T(D[D>='2023-03-01'])[S:]; e=r[even(r.index)]; od=r[odd(r.index)]; py=1.005
print('T1 MAIN even weeks n',len(e),m(e.g),'swing %.2f%%'%(100*e.y.std()),'halves',m(e.g[:'2024-06']),m(e.g['2024-07':]),'| resting',an(e.g,6e-4,py),'| taking',an(e.g,12e-4,py)); print('T2 big days',e.big.sum(),m(e.g[e.big]),an(e.g[e.big],6e-4,py),'| small',m(e.g[~e.big])); print('odd weeks (seen) all',m(od.g),'big',m(od.g[od.big]),'| both weeks',m(r.g),'big',m(r.g[r.big]),an(r.g,6e-4,2*py),'big',an(r.g[r.big],6e-4,2*py))
a=T(A)[S:]; a=a[(a.index.dayofweek>=5)&even(a.index)]; print('weekends even',m(a.g))
C=[]
for h in range(24): q=T(D[D>='2023-03-01'],h*60)[S:]; q=q[even(q.index)]; C.append((q.g.mean()*1e4,h,m(q.g)))
print('clocks even',' | '.join(f'{h}: {s}' for _,h,s in C)); print('rank of 16-17:',1+sum(c[0]>C[16][0] for c in C))
d=D[(D>=S)&even(D)]; x=np.sign(r.x.reindex(d)); print('path even',{f'{a//60}:{a%60:02d}':m(pd.Series(x.values*np.log(at(o,d,c)/at(o,d,a)),d)) for a,c in ((900,955),(955,960),(960,965),(965,970),(970,980),(980,1020))})
h=pd.read_parquet('/tmp/bk/um/h.parquet',columns=['t','c','s'],filters=[('s','==','ETHUSDT')]).set_index('t').sort_index().c; h.index=h.index+pd.Timedelta('1h'); q=lambda H:pd.Series(h.reindex((pd.DatetimeIndex(d2)+pd.Timedelta(hours=H)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)).values,d2)
d2=D[D>='2023-06-20']; g=(-np.sign(np.log(q(16)/q(16).shift()))*np.log(q(17)/q(16))).dropna()[S:]; print('Ether even',m(g[even(g.index)]),'odd',m(g[odd(g.index)]))
u=A0=None; Z=dw[(dw.abs()>1e-9)&(dw.index>=S)&(dw.index<'2025-06-30')&(dw.index.hour==18)]; Z=Z[even(Z.index)]; to=pd.DatetimeIndex(Z.index.normalize()+pd.Timedelta(hours=17)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); s=pd.Series(-Z.values*np.log(o.reindex(to,method='ffill').values/P(Z.index,0)),Z.index); print('O2 wait of 18 UTC orders n',len(Z),'turnover %.1f'%(Z.abs().sum()/py),'%.2f (%.2f) points'%(100*s.sum()/py,100*(s**2).sum()**.5/py))
B0=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); j=pd.DataFrame(dict(g=r.g-6e-4)).join(B0[['e1','sideways','false']]); print('link with Bitcoin half %.2f'%j.g.corr(j.e1),'| net resting on sideways days, both weeks',m(j.g[j.sideways==True]),'n',int((j.sideways==True).sum()),'others',m(j.g[j.sideways==False]))
