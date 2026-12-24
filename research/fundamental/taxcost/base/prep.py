import sys; sys.path.insert(0,'/home/user/wt/5zn00n/research/three')
from base3 import *
X=best(); X=X.fillna(0); X['best']=.5*X.btc+.5*X.carry+.5*X.gold; X.to_parquet('/tmp/work/taxcost/audit/engine_series.parquet')
p=px6(); P,days=gold_world(); O={}
C4=dict(band=.2,cap=.85); C1=dict(band=.1,cap=1.)
def hb(h,**c):
    q=p[p.index.hour==h]; x=q.values[None]; H=V.leg('btc',x,np.ones_like(x,bool),0*x,0*x,'A0',**c)[0]; return pd.Series(H[0],q.index)
new=pd.DataFrame({h:hb(h,**C4) for h in HOURS}); old=hb(0,**C1)
W=pd.DataFrame({f'new{h}':new[h].reindex(p.index) for h in HOURS}); W['old0']=old.reindex(p.index); W['px']=p; W.to_parquet('/tmp/work/taxcost/audit/btc6.parquet')
pg=100*np.cumprod(1+P['rg'],1); g={}
for n,c in (('new',C4),('old',C1)): g[n]=V.leg('gold',pg,P['dg'],P['fg'],P['ir'],'A0',gold_spot=True,cash=True,**c)[0][0]
G=pd.DataFrame(dict(px=pg[0],dec=P['dg'][0],new=g['new'],old=g['old'],ir=P['ir'][0],fb=P['fb'][0],rb=P['rb'][0]),index=days); G.to_parquet('/tmp/work/taxcost/audit/gold_day.parquet'); print(G.tail(3)); print('LOW',Z.LOW, 'fb by year',(G.fb.groupby(G.index.year).mean()*365).round(3).to_dict())
def s(x): e=np.cumprod(1+x); return [round(float(z),3) for z in (100*(e[-1]**(365/len(x))-1),36500*x.mean(),x.mean()/x.std()*365**.5,100*(e/np.maximum.accumulate(np.r_[1,e])[1:]-1).min())]
Y=X.copy(); Y['gold']=Y.gold.shift(-1).fillna(0); Y['best']=.5*Y.btc+.5*Y.carry+.5*Y.gold
for a,b in (('2020-01-01','2025-06-26'),('2016-01-01','2025-06-30'),('2016-01-01','2019-12-31')): print(a,b,'published',s(X.best[a:b].values),'gold on its own day',s(Y.best[a:b].values))
