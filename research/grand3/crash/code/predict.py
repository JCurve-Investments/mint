"""What should be predicted? Walk forward by year on filled orders of the old sets: equal size against size by predicted chance of profit, expected net profit, downside; same average money. Exit forms in turn."""
from port import *
from sklearn.linear_model import Ridge,LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor,HistGradientBoostingClassifier
V=['br','dbr','br5','med15','btc15','btc60','btc1440','own15','own5','own60','own1440','dist','vol','vr15','lqv','age']
def prep(r): r=r.assign(lqv=np.log10(r.qv24.clip(lower=1)));return r
def size(score,trainscore):
    """weight 0 to 2 by rank of the score inside the training scores: average 1 on the training set"""
    return 2*np.searchsorted(np.sort(trainscore),score)/len(trainscore)
if __name__=='__main__':
    K=sys.argv[1];O={}
    r=pd.concat([prep(L(k)).assign(net=lambda x:x.raw-cost(x,k)) for k in K],ignore_index=True).dropna(subset=V).reset_index(drop=True);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=pd.concat([pd.Series(cost(r[r.k==k],k),index=r.index[r.k==k]) for k in K]).sort_index().values
    _,pf=exit_rule(cp,op,brp,ref,frac=1.);T=dict(half=r.net.values,full=pf-c);dd=np.nanmin(cp[:,1:61],1);yr=r.m.str[:4].astype(int).values;Z=r[V].rank(pct=True).values-.5  # ranks replaced below by training ranks
    ys=range(2021,2026)
    for tn,y in T.items():
        P={n:np.full(len(r),np.nan) for n in('ridge','trees','chance','trees chance','downside','random')};W={n:np.full(len(r),np.nan) for n in P}
        for t in ys:
            tr=(r.ts.values+86400000*2<pd.Timestamp(f'{t}-01-01').value//10**6);te=yr==t
            def R(M): return np.stack([np.searchsorted(np.sort(r[v].values[tr]),r[v].values[M])/tr.sum()-.5 for v in V],1)
            A,B=R(tr),R(te);w=1/r.groupby('d').ts.transform('size').values[tr]**.5;yc=np.clip(y,-.15,.15)
            m={'ridge':Ridge(alpha=30).fit(A,yc[tr],sample_weight=w),'trees':HistGradientBoostingRegressor(max_depth=3,max_iter=80,learning_rate=.05,min_samples_leaf=60).fit(A,yc[tr],sample_weight=w),'downside':Ridge(alpha=30).fit(A,np.clip(dd,-.2,0)[tr],sample_weight=w)}
            mc={'chance':LogisticRegression(C=.05,max_iter=500).fit(A,y[tr]>0,sample_weight=w),'trees chance':HistGradientBoostingClassifier(max_depth=3,max_iter=80,learning_rate=.05,min_samples_leaf=60).fit(A,y[tr]>0,sample_weight=w)}
            for n,q in m.items(): P[n][te]=q.predict(B);W[n][te]=size(P[n][te],q.predict(A))
            for n,q in mc.items(): P[n][te]=q.predict_proba(B)[:,1];W[n][te]=size(P[n][te],q.predict_proba(A)[:,1])
            z=np.random.default_rng(t).random(te.sum());P['random'][te]=z;W['random'][te]=2*z
        o=np.isfinite(P['ridge']);b0=ser(r.ts[o],(r.w*y)[o]);print(f'\n{K} exit {tn}: filled {o.sum()}, share profitable {(y[o]>0).mean():.2f}');show('equal size',st(b0,'2021-01-01'))
        for n in P:
            w=W[n][o];w=w/w.mean() if 1 else w;q=st(ser(r.ts[o],(r.w[o]*y[o]*w)),'2021-01-01');dif=st(ser(r.ts[o],(r.w[o]*y[o]*(w-1))),'2021-01-01')
            # rank link inside days and overall
            z=pd.DataFrame(dict(p=P[n][o],y=y[o],d=r.d.values[o]));g=z.groupby('d');dz=z[g.y.transform('size')>=5];wi=dz.groupby('d').apply(lambda q:q.p.corr(q.y,method='spearman'),include_groups=False);bt=g.mean();show(f'size by {n}',q);print(f"      gain {dif['pts']:.2f} ({dif['se']:.2f}); rank link all {z.p.corr(z.y,method='spearman'):.2f}, within days {wi.mean():.2f} ({wi.std()/len(wi)**.5:.2f}, {len(wi)} days), between days {bt.p.corr(bt.y,method='spearman'):.2f}; top fifth {100*z.y[z.p>=z.p.quantile(.8)].mean():.2f}% bottom fifth {100*z.y[z.p<=z.p.quantile(.2)].mean():.2f}%")
