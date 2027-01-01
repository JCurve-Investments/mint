"""T4 money reading at breaks: size 1.5 when open contracts have risen (dO>0), .5 when not. usage: t4m.py dev|exam (after t14.py same mode)"""
from lib import *
mode=sys.argv[1]; P,r=prices(); e=pd.read_pickle(f'/tmp/binfo/e_{mode}.pkl').dropna(subset=['dO','y20']); L=r.fillna(0).cumsum(); sw=r.rolling(60,min_periods=40).std()
def look(T,n): q=T.stack().rename(n).reset_index(); q.columns=['D','m',n]; return q
e=e.merge(look(sw,'sw'),on=['D','m'],how='left').merge(look((L-L.shift(20))/sw/20**.5,'p20'),on=['D','m'],how='left').merge(look((L-L.shift(120))/sw/120**.5,'p120'),on=['D','m'],how='left').merge(look(np.log(r.rolling(5).std()/sw),'v5'),on=['D','m'],how='left')
for c in('p20','p120'): e[c]*=e.s
def net(e,a,y,cs):
    e=e.dropna(subset=[a,y]+cs).copy(); X=np.c_[tuple(rank(e[c]) for c in cs)]; e['ra']=res(rank(e[a]),X); e['ry']=res(rank(e[y]),X); return blink(e,'ra','ry')
led('T4','net of own past 20, 120 day moves and swing',net(e,'dO','y20',['p20','p120','v5'])); e['yr']=e.D.dt.year
for g,ms in dict(metal='GC=F SI=F HG=F PL=F PA=F',energy='CL=F HO=F RB=F NG=F',farm='ZC=F ZS=F ZW=F ZL=F ZM=F KC=F SB=F CT=F OJ=F LE=F HE=F GF=F ZO=F',fx='6E=F 6J=F 6B=F 6C=F 6A=F 6S=F 6M=F 6N=F',rate='ZB=F ZN=F ZF=F ZT=F',share='^GSPC ^N225 IJR DIA').items(): led('T4',' '+g,blink(e[e.m.isin(ms.split())],'dO','y20'))
def money(e,cost,name,w=None):
    g=(e.y20-2*cost*1e-4/(e.sw*20**.5)).values; w=np.where(e.dO>0,1.5,.5) if w is None else w; U,i=np.unique(e.D.dt.to_period('M').astype(str),return_inverse=True); T=len(U); m0,m1=np.bincount(i,g),np.bincount(i,w*g); l0,l1=np.bincount(i,np.minimum(g,0)),np.bincount(i,np.minimum(w*g,0)); rng=np.random.default_rng(1)
    def f(j): a,b=m0[j].std(),m1[j].std(); return 10*12**.5*(m1[j].mean()/b-m0[j].mean()/a),100*(1-l1[j].sum()/b/(l0[j].sum()/a))
    o=f(np.arange(T)); B=np.array([f(rng.integers(0,T,T)) for _ in range(2000)]); t=pd.DataFrame(dict(m=e.m.values,g=g,w=w)).sort_values('g',ascending=False).groupby('m').head(10); led('T4$',f'{name} cost {cost}bp a side: points/yr at 10% swing',(o[0],B[:,0].std(),len(e))); led('T4$',f'{name} loss saved %, ten best kept {100*(t.g*t.w).sum()/t.g.sum()*m0.std()/m1.std():.0f}%',(o[1],B[:,1].std(),len(e))); return o
for c in(3,6): money(e,c,'panel',)
money(e[e.m=='GC=F'],2,'gold'); rng=np.random.default_rng(3); w=np.where(e.dO>0,1.5,.5); import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): Z=np.array([money(e,3,'x',rng.permutation(w)) for _ in range(40)])
print('random sizes: points',Z[:,0].mean().round(2),Z[:,0].std().round(2),' loss saved',Z[:,1].mean().round(2),Z[:,1].std().round(2)); print('dO>0 share',(e.dO>0).mean().round(2),'mean y20 up/down',e.y20[e.dO>0].mean().round(3),e.y20[e.dO<=0].mean().round(3))
