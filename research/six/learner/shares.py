"""Division B: experts' daily returns on real markets. Nothing from July 2025 on."""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
import spec as S0; from spec import *; import real as RL; import pickle,os   # real before rules5: another real.py lies on its path
from rules5 import bookf,sw,roll,raw,soft as soft5,L5
SL=(100,150,200); COLS=['F','C','H','S','O']; END=pd.Timestamp('2025-07-01')
def eng6(W,looks,sizev=None):
    """E1's Bitcoin rule on 6-hour bars, four daily phases; same as spec.weights()['E1'] for looks 20..40"""
    p=W['p'][:-1]; n=len(p); O=[]; V=np.full(n,np.nan)
    for h in range(4):
        q=p[h::4].copy(); v=evol(q); vv=np.fmax(v,1e-5); m=S0.mean(q,200); lo=np.where(m==m,np.where(q<m,1,2),0); s=vv if sizev is None else sizev(h,vv); w0=np.minimum(.4/(np.fmax(s,1e-5)*365**.5),1.); w0=np.where(v==v,w0,np.nan); V[h::4]=v
        O.append(np.repeat(np.r_[0.,np.mean([book(q,S0.soft(mv(q,vv,L)),w0,lo,.15) for L in looks],0)],4)[4-h:][:n])
    return np.mean(O,0),np.nan_to_num(V,nan=.03)
def pack(F,O,ir,H,idx): return pd.DataFrame(dict(F=F,C=ir,H=H,S=.5*F+.5*ir,O=O),index=idx)
def btcgold():
    W=RL.btc(); w,V=weights(W); r,_=one(W,w['E1'],V); e,_=eng6(W,L5); assert np.abs(e-w['E1']).max()<1e-12
    o,_=one(W,w['slow'],V); n=len(r); ir=W['ir'][:n]/365; q=W['p'][::4]; m=q[1:n+1]/q[:n]-1; B=pack(r,o,ir,.5*m+.5*ir,pd.DatetimeIndex(W['days'])[:n]); B=B[B.index>='2015-10-01']
    W=RL.gld(); w,V=weights(W); r,_=one(W,w['E1'],V); n=len(r); ir=W['ir'][:n]/252; p=W['p']; m=p[1:n+1]/p[:n]-1
    # opposite horizon for gold (engine: 50 over 200 days, slow): the same soft rule at 20 to 40 days
    q=p[:-1]; v=evol(q); vv=np.fmax(v,1e-5); w0=np.minimum(.12/(vv*252**.5),1.); w0=np.where(v==v,w0,np.nan); f=np.mean([book(q,S0.soft(mv(q,vv,int(round(L*252/365)))),w0,np.zeros(len(q)),.15) for L in L5],0); o,_=one(W,f,V)
    G=pack(r,o,ir,.5*m+.5*ir,pd.DatetimeIndex(W['days'])[:n]); return B,G[G.index>='2006-01-01']
def coins():
    P,_=pickle.load(open('/tmp/bk/coins_p.pkl','rb')); T=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100; O={}
    for k in P:
        p=P[k].dropna(); 
        if len(p)<4*600: continue
        p=p[p.index>=p.index[p.index.hour==0][0]]; n=(len(p)-1)//4*4; p=p.iloc[:n+1]; x=p.values.astype(float); d=p.index[:-1][::4]; ir=T.reindex(d,method='ffill').values
        W=dict(asset='btc',p=x,lo=np.ones(n),ir=ir,fund=ir*0,hurt=np.ones(n),stop=np.zeros(n,bool),fail=None); a,V=eng6(W,L5); b,_=eng6(W,SL); r,_=one(W,a,V); o,_=one(W,b,V); q=x[::4]; m=np.clip(q[1:]/q[:-1]-1,-.95,2.)
        if np.abs(q[1:]/q[:-1]-1).max()>4: continue                                     # renamed or relisted ticker
        D=pack(r,o,ir/365,.5*m+.5*ir/365,d).iloc[250:]; O[k]=D
    return O
def yahoo(scale=.30):
    """E1's rule on daily closes, notional so that the planned swing is near 18% (futures style: excess return + T-bills), .05% cost of what is traded"""
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj','kind']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); y=y[(y.date<END)&~y.m.isin(['^VIX','^IRX'])]; y['p']=y.adj.where(y.adj>0,y.c); T=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100; O={}; K={}
    for m,g in y.groupby('m'):
        s=g.set_index('date').p.dropna(); s=s[~s.index.duplicated()]; s=s[s>0]
        if len(s)<1512: continue
        p=s.values.astype(float); n=len(p); ppy=252.; v=np.nan_to_num(sw(p),nan=1.); vy=v*ppy**.5; tg=.7*pd.Series(vy).expanding(60).median().fillna(9.).values; w0=np.minimum(tg/np.maximum(vy,1e-4),1.); k=ppy/365; ma=roll(p,int(200*k)); one_=np.ones(n)
        E=lambda LL: np.mean([bookf(p,soft5(raw(p,v,max(2,int(round(L*k))))),w0,ma,one_,.15,1.,ppy,.2) for L in LL],0)
        t=T.reindex(s.index,method='ffill').fillna(.03).values; dt=np.r_[np.diff(s.index.values).astype('timedelta64[D]').astype(float),1]; ir=t/365*dt; ex=np.r_[p[1:]/p[:-1]-1,0]-ir; u=np.clip(ex/np.maximum(tg,.01)*scale,-.6,.6); a=lambda h: h*u+ir-.0005*np.abs(np.diff(h,prepend=0))*scale/np.maximum(tg,.01)
        O[m]=pack(a(E(L5)),a(E(SL)),ir,.5*u+ir,s.index).iloc[252:-1]; K[m]=g.kind.iloc[0]
    return O,K
if __name__=='__main__':
    import time; t=time.time(); B,G=btcgold(); print('btc,gold ok',time.time()-t); C=coins(); print(len(C),time.time()-t); Y,K=yahoo(); print(len(Y),time.time()-t); pickle.dump((B,G,C,Y,K),open('/tmp/six_learner.pkl','wb'))
    b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).e1; print('equal to base_btc',(b-B.F).abs().max())
    for n,X in(('btc',B),('gold',G)):
        y=365 if n=='btc' else 252; print(n,(X.sub(X.C,axis=0).mean()*y*100).round(1).to_dict(),(X.sub(X.C,axis=0).std()*y**.5*100).round(1).to_dict())
