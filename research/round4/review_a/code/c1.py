"""Claim 3: lock-out corrections on the team's coins (their downloaded prices, my program) and on the Binance panel; brake on shuffled days"""
from eng import *
O={}
def runm(p,rule,mode,brake=.15,cost=.0015):
    v=ew(p,LAM); s=np.zeros(len(p)); s[30:]=p[30:]>p[:-30]; m=pd.Series(p).rolling(200).mean().values; lo=np.nan_to_num(p<m)*np.isfinite(m)>0
    w=book(p,np.nan_to_num(s*np.minimum(.4/np.maximum(v*365**.5,1e-6),1)),lo,rule,.2,.85,brake,.5,mode); r=np.r_[0,p[1:]/p[:-1]-1]; pw=np.r_[0,w[:-1]]; return pw*(r-.03/365)-np.abs(np.diff(w,prepend=0))*cost,w
def pieces(p):
    p=p.dropna(); p=p[p>0]; r=p.pct_change(); gap=p.index.to_series().diff().dt.days; e=np.r_[0,np.flatnonzero((r>5)|(r<-.97)|(gap>5).values),len(p)]; i=int(np.argmax(np.diff(e))); return p.iloc[e[i]:e[i+1]]
def panels():
    c=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date','c']); c['date']=pd.to_datetime(c.date); c=cut(c.set_index('date')).reset_index(); C=c.pivot_table(index='date',columns='s',values='c').astype(float)
    st=('USDC','TUSD','BUSD','PAX','DAI','FDUSD','USDP','USDS','EUR','GBP','AUD','TRY','UST','SUSD','AEUR','XUSD','USD1','WBTC','WBETH','BNSOL','BTC'); C=C[[k for k in C if not k.startswith(st) and not any(z in k for z in('UPUSDT','DOWNUSDT','BULLUSDT','BEARUSDT'))]]
    a={k:pieces(C[k]) for k in C}; a={k:v for k,v in a.items() if len(v)>=500}
    d=pd.read_parquet('/tmp/e8/raw/r4_plan/cm.parquet'); print(d.shape,d.head(3)); d.columns=[str(x).lower() for x in d.columns]
    return a,d
if __name__=='__main__':
    a,d=panels()
    d['d']=pd.to_datetime(d.d); W=d.pivot_table(index='d',columns='s',values='p').astype(float)
    W=cut(W); b={k:pieces(W[k].astype(float)) for k in W}; b={k:v for k,v in b.items() if len(v)>=1000}; b1={k:v['2017-08-01':] for k,v in b.items() if len(v['2017-08-01':])>=1000}; print(len(a),len(b),len(b1))
    for nm,P in(('Binance panel',a),("team's coins since Aug 2017",b1)):
        for rule in(1.,.5):
            Z={m:pd.DataFrame({k:pd.Series(runm(v.values,rule,m)[0],v.index) for k,v in P.items()}) for m in(0,1,2)}; ok=(Z[0].std()>0)&(Z[1].std()>0)
            for m in(1,2):
                A,B=Z[m].loc[:,ok],Z[0].loc[:,ok]; A,B=A/A.std(),B/B.std(); D_=(A-B); x=D_.mean()*365**.5; day_=D_.sum(axis=1).values; cnt=D_.notna().sum(axis=1).values; rng=np.random.default_rng(3); n=len(day_); ca,cc=np.r_[0,np.cumsum(day_)],np.r_[0,np.cumsum(cnt)]; i=rng.integers(0,n-90,(1000,n//91)); se=((ca[i+91]-ca[i]).sum(1)/(cc[i+91]-cc[i]).sum(1)).std()*365**.5
                O[f'{nm}, 200-day {rule<1}, {["","FIRST","EVENT"][m]}']=o=dict(gain=float(x.mean()),se=float(se),better=float((x>0).mean()),n=int(ok.sum())); print(nm,rule,m,o,flush=True)
    # brake against no brake at the same average size and at equal swing: real days and shuffled days
    rng=np.random.default_rng(9); keys=[k for k in a][:200]
    def cost(P,seed=None,L=1):
        o=[]
        for k in keys:
            p=P[k].values; r=np.r_[p[1:]/p[:-1]-1]
            if seed is not None: n=len(r); s=rng.integers(0,n-L+1,n//L+1); r=r[(s[:,None]+np.arange(L)).ravel()[:n]]
            q=np.r_[1,np.cumprod(1+r)]; x,_=runm(q,1.,2); y,_=runm(q,1.,2,brake=9.)
            if x.std()>0 and y.std()>0: o.append((x.mean()/x.std()-y.mean()/y.std())*365**.5)
        return float(np.mean(o))
    re=cost(a); O['brake less no brake, Sharpe, real']=re
    for L in(1,21): z=[cost(a,1,L) for _ in range(8)]; O[f'shuffled, blocks {L}']=[float(np.mean(z)),float(np.std(z))]
    print(re,O['shuffled, blocks 1'],O['shuffled, blocks 21'])
    # the same question asked across histories: pooled mean over pooled swing (no selection by one finished history)
    g=np.random.default_rng(4); n=3650; X=[];Y=[]
    for _ in range(600):
        q=np.r_[1,np.cumprod(1+g.standard_t(4,n)*.03/2**.5+.0008)]; X.append(runm(q,1.,2,cost=0)[0]); Y.append(runm(q,1.,2,brake=9.,cost=0)[0])
    X,Y=np.array(X),np.array(Y); s=lambda z:z.mean()/z.std()*365**.5; O['made-up, independent days: brake less none']=dict(mean_of_single_histories=float(np.mean([s(x)-s(y) for x,y in zip(X,Y)])),pooled=float(s(X)-s(Y))); print(O['made-up, independent days: brake less none'])
    json.dump(O,open(OUT+'c1_lockout.json','w'),indent=1)
