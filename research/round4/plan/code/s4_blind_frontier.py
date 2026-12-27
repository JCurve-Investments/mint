from sim import *
X=load(); rng=np.random.default_rng(3); B=1500; b=beliefs(rng,B); w=pool_w(X); lam=price(X,b['m'],w); ix=draw(rng,B,2008,X); f=np.float32
tr=(X['l'][ix]-lam[:,None]*X['rl'][ix]+b['cheap'][:,None]/36500).astype(f); cr=((X['crash'][ix]+b['crash'][:,None]/36500)*10).astype(f); re=(X['res'][ix]+b['res'][:,None]/36500).astype(f); tb=X['tb'][ix].astype(f)
def stat(t,c,r): e=np.cumsum(np.log1p(t*tr+c*cr+r*re+(1-t)*tb),1); u=np.maximum(np.maximum.accumulate(e,1),0); return 100*np.expm1(e[:,-1]*365/2008),100*-np.expm1(-(u-e).max(1))
G=[]
for r in(0,.2,.4):
    for c in(0,.04,.08,.1):
        for i in range(0,101,2):
            t=i/100
            if .9*t+c+r>1.0001: continue
            a,d=stat(t,c,r); G.append((t,c,r,np.median(a),np.quantile(a,.05),np.quantile(a,.95),np.median(d),*[100*(d<=z).mean() for z in(1,2,3,5,7.5,10)]))
G=pd.DataFrame(G,columns=['trend','crash','reserve','ret','lo','hi','fall5','u1','u2','u3','u5','u7.5','u10']); pub=pd.read_csv(REP+'refine/final/out/frontier_final.csv').set_index('target_fall'); O=[]
for z in(1,2,3,5,7.5,10):
    g=G[G.fall5<=z]; x=g.loc[g.ret.idxmax()]; h=g[g.reserve==0]; y=h.loc[h.ret.idxmax()]; k=G[G[f'u{z}']>=80]; q=k.loc[k.ret.idxmax()]; p=pub.loc[z]
    O.append(dict(target=z,trend=x.trend,crash=x.crash,reserve=x.reserve,ret=x.ret,lo=x.lo,hi=x.hi,fall5=x.fall5,under=x[f'u{z}'],ret_no_reserve=y.ret,trend_no_reserve=y.trend,careful=q.ret,careful_trend=q.trend,pub_ret=p.planned_return,pub_trend=p.trend,pub_lo=p.planned_return_low,pub_hi=p.planned_return_high,pub_no_reserve=p.without_reserve_return,pub_careful=p.careful_return,gap=x.ret-p.planned_return))
O=pd.DataFrame(O).round(2); print(O.to_string()); O.to_csv(OUT+'blind_frontier.csv',index=False)
