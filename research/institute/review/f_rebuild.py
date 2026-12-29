"""own account (from raw files) extended to E1: five lengths a start hour"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/fusion/audit'); import rebuild as R; from rebuild import *
def btc5(p,gentle,band):
    n=len(p); W=[]; V=np.full((4,n),.04)
    for h in range(4):
        q=p[h::4]; v=swing(q); a=pd.Series(q).rolling(200).mean().values; j=np.arange(n); ix=(j-h)//4
        for L in(20,25,30,35,40):
            m=np.r_[np.zeros(L),q[L:]/q[:-L]-1]*(30/L)**.5; b=one_book(q,m>0,v,a,.40,365,True,band,m); W.append(np.where(j>=h,b[np.maximum(ix,0)],0.))
        V[h]=np.where(j>=h,np.nan_to_num(v,nan=.04)[np.maximum(ix,0)],.04)
    return np.mean(W,0),V.mean(0)
K=pd.read_csv('/home/user/mint/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)['crash orders cautious']; K=K[K.index<END].reindex(DAY).fillna(0).values
def show(n,z,**k): r=account(z,crash=K,**k)[0]; print(n,k,*[f'{a:.2f}/{b:.2f}' for a,b in(m(r,'2020-01-01'),m(r,'2015-10-01'))])
show('Full Trend',0); show('gentler',1); old=R.bitcoin; R.bitcoin=btc5; show('E1',1); show('E1',1,fund='zero'); show('E1',1,cost_b=.0008); show('E1',1,cal=False); r=account(1)[0]; print('E1 without crash income',m(r,'2020-01-01'),m(r,'2015-10-01'))
