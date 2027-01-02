"""How far does looking at many lines explain the small-deliveries lead? Joint time shifts of all 12 lines of the first design; other hub rule; overlap of clues (no price)."""
from test import *
C=ctl(lp,sw); Y=fwd(lp,sw,5); z=Zs['all']
def lines(f):
    h=np.load(f); V=lambda a,lo,hi:np.log(pd.Series(h[a][:,lo:hi,1].sum(1),DD).rolling(7).sum()+1); q={}
    D={k:V('D',*v) for k,v in dict(s=(0,6),m=(6,13),l=(13,20),a=(0,20)).items()}; W={k:V('W',*v) for k,v in dict(s=(0,6),l=(13,20)).items()}
    q=dict(main=D['l']-D['s'],Dl=D['l'],Dm=D['m'],Ds=D['s'],Da=D['a'],Wr=W['l']-W['s'],Wl=W['l'],Ws=W['s'],nl=W['l']-D['l'],ns=W['s']-D['s'],nn=W['l']-D['l']-W['s']+D['s'],mi=np.log(pd.Series(h['M'][:,0],DD).rolling(7).sum()+1)); return pd.DataFrame({k:std(v) for k,v in q.items()}).reindex(P.index)
A=lines('/tmp/who/hist.npz'); d=pd.concat([A.shift(1),Y.rename('y'),C],axis=1)[z].dropna(); K=np.apply_along_axis(rankdata,0,d.values); k=A.shape[1]; n=len(d); X=np.c_[np.ones(n),K[:,k+1:]]; H=np.linalg.pinv(X); rs=lambda M:M-X@(H@M); y=rs(K[:,k])
def L(Q): a=rs(Q); return (a*y[:,None]).sum(0)/np.sqrt((a*a).sum(0)*(y@y))
v=L(K[:,:k]); g=np.random.default_rng(7); S=np.array([L(np.roll(K[:,:k],j,0)) for j in g.integers(60,n-60,1500)]); sd=S.std(0); t=v/sd; mx=np.abs(S/sd).max(1); print({c:f'{a:+.3f} ({b:.3f})' for c,a,b in zip(A,v,sd)}); print('chance that the best of the 12 lines is this good by luck',(mx>=abs(t[3])).mean())
B=lines('/tmp/who/hist50.npz')
for nm in('early','late','all'): show('stricter hub, small deliveries '+nm,link(B.Ds.shift(1),Y,C,Zs[nm]))
for lo,hi in((0,2),(2,4),(4,6),(6,8),(8,10)): h=np.load('/tmp/who/hist.npz'); show(f'lots {2**(lo/2):.1f} to {2**(hi/2):.1f} BTC, all',link(std(np.log(pd.Series(h["D"][:,lo:hi,1].sum(1),DD).rolling(7).sum()+1)).reindex(P.index).shift(1),Y,C,z))
o=pd.read_csv('/tmp/binfo/obm/spent_value_ge365d_btc.csv',parse_dates=['date']).set_index('date').value[:'2025-06-30']; w=std(np.log(o.rolling(7).sum()+1)).reindex(P.index)
for nm in('early','late'): print('overlap of the clue with old coins spent (no price)',nm,round(A.Ds[Zs[nm]].corr(w[Zs[nm]],method='spearman'),2),'with past 30-day move',round(A.Ds[Zs[nm]].corr(C.m30[Zs[nm]],method='spearman'),2),'with swing',round(A.Ds[Zs[nm]].corr(sw[Zs[nm]],method='spearman'),2),'own link 30 days later',round(A.Ds[Zs[nm]].corr(A.Ds[Zs[nm]].shift(30),method='spearman'),2))
show('after 1-year move and 200-day state, all',link(A.Ds.shift(1),Y,C.assign(y1=lp.diff(365),s7=r1.rolling(7).std()),z))
