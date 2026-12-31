from sim import *
X=load(); W=World(X); R=[]
for t in(.52,.62,.74,1.,1.32,1.56):
    a,b=.23*t,.41*t; z=show(stats(W.run(a,b))); f=show(stats(W.run(a,b,full=True))); R.append(dict(split=f'{a:.2f}/{b:.2f}',ret=z['ret'],lose=z['lose'],any10=z['any10'],fall=z['fall'],fall20=z['fall20'],ret_full=f['ret'],lose_full=f['lose'],ff=f['fall'],ff20=f['fall20']))
for s in(.23,.33,.485,.51): 
    z=show(stats(W.run(s/2,s/2))); f=show(stats(W.run(s/2,s/2,full=True))); R.append(dict(split=f'fused {s}',ret=z['ret'],lose=z['lose'],any10=z['any10'],fall=z['fall'],fall20=z['fall20'],ret_full=f['ret'],lose_full=f['lose'],ff=f['fall'],ff20=f['fall20']))
# noise of the comparison from the record itself: redraw the ten-year record 40 times
rng=np.random.default_rng(3); d=[]
for j in range(40):
    ix=blocks(rng,1,len(X),len(X),91)[0]; Y=X.iloc[ix].copy(); Y.index=X.index; V=World(Y,N=1500,seed=j); p=stats(V.run(.23,.41)); lo,hi=.3,.75
    for _ in range(7):
        m=(lo+hi)/2; q=stats(V.run(m/2,m/2)); lo,hi=(m,hi) if np.median(q['ret'])<np.median(p['ret']) else (lo,m)
    d.append((100*((p['y']<0).mean()-(q['y']<0).mean()),100*(np.median(p['fall'])-np.median(q['fall']))))
d=np.array(d); print('record redrawn: SPLIT less fused at the same return: chance',d[:,0].mean().round(1),d[:,0].std().round(1),'fall',d[:,1].mean().round(1),d[:,1].std().round(1))
D=pd.DataFrame(R).round(1); D.to_csv('out_menu_split.csv',index=False); print(D.to_string())
