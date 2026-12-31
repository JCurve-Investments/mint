"""Task 5b: does the past two years' trend profit of the other markets say anything about a market's next year?"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/institute')
from rules5 import *
import pandas as pd
END=pd.Timestamp('2025-07-01'); T=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100
def trend(p,d,ppy,kind):
    """E1's Bitcoin form (kind b) or gold form (g), causal size for equal planned swing; -> daily excess of rule, daily excess of the market, holding"""
    n=len(p); v=np.nan_to_num(sw(p),nan=1.); vy=v*ppy**.5; tg=.7*pd.Series(vy).expanding(60).median().fillna(9.).values; w0=np.minimum(tg/np.maximum(vy,1e-4),1.); k=ppy/365; m=roll(p,int(200*k)); one=np.ones(n); br=.15
    if kind=='b': H=np.mean([bookf(p,soft(raw(p,v,max(2,int(round(L*k))))),w0,m,one,br,1.,ppy,.2) for L in L5],0)
    else: a=roll(p,int(50*k)); H=bookf(p,np.where(a>m,1.,0.),w0,np.full(n,np.nan),one,br,0.,ppy,.2)
    H[:int(250*k)]=0; ir=T.reindex(d,method='ffill').fillna(.03).values/365; dt=np.r_[1,np.diff(d.values).astype('timedelta64[D]').astype(float)]
    r=np.r_[0,p[1:]/p[:-1]-1]-ir*dt; r=np.clip(r,-.9,2.); h=np.r_[0,H[:-1]]; return h*r/np.maximum(np.r_[9,tg[:-1]],.01),r/np.maximum(np.r_[9,tg[:-1]],.01),h
def load():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); y=y[(y.date<END)&~y.m.isin(['^VIX','^IRX'])]; y['p']=y.adj.where(y.adj>0,y.c); O={}
    for m,g in y.groupby('m'):
        s=g.set_index('date').p.dropna(); s=s[~s.index.duplicated()]; s=s[s>0]
        if len(s)>=1512: O[m]=(s,252.)
    h=pd.read_parquet('/tmp/bk/sp/h.parquet',columns=['t','c','s']); h=h[(h.t<END)]; h=h[h.s.astype(str).str.endswith('USDT')&(h.t.dt.hour==0)]; Q={}
    for m,g in h.groupby('s',observed=True):
        s=g.set_index('t').c.dropna(); s=s[s>0]
        if len(s)>=730: Q[m]=(s,365.)
    d=pd.read_pickle('/tmp/bk/um/d1.pkl'); d=d[d.index<END]
    for m in d:
        x=d[m].dropna(); x=x[x>0]
        if len(x)>=730 and m not in Q: Q[m]=(x,365.)
    b=REAL.p[::24][:len(RD)]; Q['BTC_long']=(pd.Series(b,index=RD),365.); return O,Q
def years(O,kind):
    R=[]
    D={}
    for m,(s,ppy) in O.items():
        x,r,h=trend(s.values.astype(float),s.index,ppy,kind); f=pd.DataFrame(dict(x=x,r=r,h=h),index=s.index).iloc[int(ppy):]; D[m]=f.x
        for yr,g in f.groupby(f.index.year):
            if len(g)>=.9*ppy: R.append((m,yr,g.x.sum(),g.x.sum()-g.h.mean()*g.r.sum(),g.r.sum()))
    return pd.DataFrame(R,columns='m y x t hold'.split()),D
def reg(Y,X,cl):
    """slope with errors by clusters"""
    X=np.c_[np.ones(len(Y)),X]; b=np.linalg.lstsq(X,Y,rcond=None)[0]; e=Y-X@b; B=np.linalg.pinv(X.T@X); S=np.zeros((X.shape[1],)*2); u=np.unique(cl)
    for c in u: g=X[cl==c].T@e[cl==c]; S+=np.outer(g,g)
    G=len(u); V=B@S@B*G/max(G-1,1); return b[1:],np.sqrt(np.diag(V))[1:],G
def test(R,col,pred,lab,lag=2):
    W=R.pivot(index='y',columns='m',values=col); n=W.notna().sum(1); s=W.sum(1); L=(s.values[:,None]-W.fillna(0).values)/np.maximum(n.values[:,None]-W.notna().values,1); L=pd.DataFrame(L,W.index,W.columns)      # mean of the others by year
    pool=L.rolling(lag).mean().shift(1); own=W.rolling(lag).mean().shift(1); Z=pd.DataFrame(dict(Y=W.stack(future_stack=True),P=pool.stack(future_stack=True),O=own.stack(future_stack=True))).dropna(); c=Z.index.get_level_values(0).values
    X=Z[pred].values; b,e,G=reg(Z.Y.values,X,c); mid=np.median(np.unique(c)); hv=[reg(Z.Y.values[k],X[k],c[k])[0].round(2) for k in(c<=mid,c>mid)]; print(lab,col,pred,'slope',b.round(3),'(',e.round(3),') years',G,'n',len(Z),'halves',hv); return b,e
if __name__=='__main__':
    O,Q=load(); print('markets',len(O),'coins',len(Q)); SV={}
    for kind in 'bg':
        for lab,S in (('yahoo',O),('coins',Q)):
            R,D=years(S,kind); SV[kind,lab]=(R,D); print('\n==',kind,lab,'mean yearly profit in planned swings: x %.3f, timing part %.3f, holding %.3f'%tuple(R[['x','t','hold']].mean()),'pool by year',R.groupby('y').x.mean().round(2).to_dict()); print('timing by year',R.groupby('y').t.mean().round(2).to_dict())
            for col in('x','t'):
                test(R,col,['P'],lab); test(R,col,['O'],lab); test(R,col,['P','O'],lab)
            W=R.pivot(index='y',columns='m',values='x'); c=W.corr(min_periods=5).values if len(W)>5 else np.array([[np.nan]]); c=c[np.triu_indices(len(c),1)]; print('mean link of yearly profits between markets',np.nanmean(c).round(3))
            P=pd.DataFrame(D).mean(1); P=P[P.index>=pd.Timestamp('1990-01-01')]; ppy=252 if lab=='yahoo' else 365; np.savez(f'/tmp/pool_{kind}_{lab}.npz',P=P.values,d=P.index.values); print('since 2005',round(P['2005':].mean()/P['2005':].std()*ppy**.5,2),'pool ratio a year',round(P.mean()/P.std()*ppy**.5,2),'swing',round(P.std()*ppy**.5,3)); 
        # targets: gold and Bitcoin, on the pool of all Yahoo markets without gold
        R=SV[kind,'yahoo'][0]; q=R[~R.m.isin(['GLD','GC=F','SI=F'])].groupby('y').x.mean().rolling(2).mean().shift(1)
        for nm,RR in(('GC=F',R),('BTC_long',SV[kind,'coins'][0])):
            z=RR[RR.m==nm].set_index('y').x; k=pd.concat([z,q],axis=1,keys=['a','b']).dropna(); 
            b,e,G=reg(k.a.values,k.b.values[:,None],k.index.values); print(kind,nm,'next year on pool of the last two: slope',b.round(2),e.round(2),'years',G,'rank link',round(k.a.corr(k.b,method='spearman'),2))
    import pickle; pickle.dump(SV,open('/tmp/pool_sv.pkl','wb'))
