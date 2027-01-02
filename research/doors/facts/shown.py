import sys; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from prem import *
lr=np.log
def sh(n,p,t,med=250):
    z=clue(p,med); f=frame(z,t); m,e,_=panel([f],n=300); d=panel([frame(z,t,5,2)],n=300); print(f'{n:22s} {m:+.3f} ({e:.3f}) day later {d[0]:+.3f} ({d[1]:.3f}) n {len(f)} swing of premium {1e4*(p-p.rolling(med,min_periods=60).median()).std():.0f} bp',flush=True); return f
for f,s in(('SPY','spxusd'),('QQQ','nsxusd')): sh(f,spot(f,s),S(f),60)
G=[]
for f,s,x,q in(('EWG','grxeur','eurusd',1),('EWU','ukxgbp','gbpusd',1),('EWQ','frxeur','eurusd',1),('EWJ','jpxjpy','usdjpy',-1)):
    y=Y(f); lo=at(hd(s),y.index,'16:00',NY,tol=60); ac=(y.adj/y.close); p=fix(lr(y.close)-lr(lo)-q*lr(at(hd(x),y.index,'16:00',NY)))
    if f=='EWG': p[(p.index>='2020-06-10')&(p.index<='2023-12-05')]=np.nan
    G.append(sh(f,p,S(f),60))
m=panel(G,n=500); print('country funds pooled %+.3f (%.3f)'%m[:2])
for f,s in(('USO','wtiusd'),('BNO','bcousd')):
    y=Y(f); d=(lr(y.close)-lr(at(hd(s),y.index,'16:00',NY))).diff(); d=d.where(d.abs()<.01,0.); sh(f+' rolls cut',d.cumsum(),S(f),60)
gl=Y('GLTR').close; r=pd.DataFrame({k:lr(Y(k).close).diff() for k in('GLD','SLV','PPLT','PALL')}).reindex(gl.index); w=np.linalg.lstsq(r.fillna(0).values,lr(gl).diff().fillna(0).values,rcond=None)[0]; 
q={k:Y(k).close.reindex(gl.index).ffill() for k in r}; W=pd.DataFrame(q).values; co=np.linalg.lstsq(W,gl.values,rcond=None)[0]; print('GLTR holdings fit',co.round(3)); sh('GLTR basket',lr(gl)-lr(pd.Series(W@co,gl.index)),pd.Series(W@co,gl.index))
pl=Y('PLTM').close; sh('PLTM against PPLT',lr(pl)-lr(Y('PPLT').close.reindex(pl.index)),Y('PPLT').close)
