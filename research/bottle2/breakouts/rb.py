"""repair R-B on the futures data (seen)"""
import sys; sys.argv=['x','none']; exec(open('pairs.py').read().split("if __name__")[0])
a,b='2020-06-01','2025-07-01'; EE=pd.concat([events(1,a,b),events(-1,a,b)])
def rb(E,cut=1.,score='score',cost=.001,delay=0,hold=20,cap=.05,long=True):
    A=np.zeros(d.shape); ix=d.index.get_indexer(E.t); cx=d.columns.get_indexer(E.s)
    for i,c,s,v in zip(ix,cx,E[score].values,E.v.values):
        if s==s and (s>cut)==long: A[i+delay:i+delay+hold,c]=1/v
    ok0=R.notna().values; A=np.where(ok0,A,0.); K=np.where(ok0&liq.values&(sd.values>.01),1/np.maximum(sd.values,.01),0.); wk=np.arange(len(K))//7*7; K=np.where(ok0,K[wk],0.); ok=((A>0).sum(1)>=3)&((K>0).sum(1)>=20)
    n=lambda x:x/np.maximum(x.sum(1),1e-12)[:,None]
    def capd(x):
        for _ in range(3): x=n(np.minimum(x,cap))
        return x
    w=np.where(ok[:,None],.5*n(A)-.5*capd(n(K)),0.); w=w if long else -w; t=np.abs(np.diff(w,axis=0,prepend=0*w[:1])).sum(1); g=(w*R.fillna(0).values).sum(1); f=-(w*FN.values).sum(1); o=pd.DataFrame(dict(net=g+f-cost*t,price=g,fund=f,cost=-cost*t,on=ok),index=d.index); return o[a:'2025-06-29']
if __name__=='__main__':
    m=rb(EE); show('R-B both kinds',m); show('highs only',rb(events(1,a,b))); show('lows only',rb(events(-1,a,b))); show('short the worse half',rb(EE,long=False)); show('all events (no clue)',rb(EE,cut=-9.)); show('taker only',rb(EE,.5,'r_taker')); show('double cost',rb(EE,cost=.002)); show('day late',rb(EE,delay=1)); show('stricter 1.2',rb(EE,1.2)); show('hold 10',rb(EE,hold=10)); show('hold 40',rb(EE,hold=40)); m.to_csv('rb.csv')
    z=[]
    for k in range(20): Q=EE.copy(); Q['score']=rng.permutation(Q.score.values); z.append(36500*rb(Q).net.mean())
    print('shuffled scores',np.mean(z).round(1),np.std(z).round(1),max(z).round(1))
    B=pd.read_csv('../base_btc.csv',index_col=0,parse_dates=True); j=m.join(B,how='inner'); print('link with E1',j.net.corr(j.e1).round(3),'with Bitcoin',j.net.corr(np.log(j.close).diff().shift(-1)).round(3)); print({c:round(36500*j.net[j[c].astype(bool)].mean(),1) for c in('sideways','false','rally_decline')},'E1 quarters lost:',round(36500*j.net[j.groupby(j.index.to_period('Q')).e1.transform('sum')<0].mean(),1))
