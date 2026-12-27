from two import *
lab.ready(); J=[]; M=[]
for b in 'ABC':
    for s in range(24000,24250):
        r=lab.world(b,'none',s)[0]; J.append([b]+[100*np.abs(np.diff(soft2.run(r,**P1,**o)[4],axis=0)).max() for o in ({},dict(dl=1))])
J=pd.DataFrame(J,columns=['b','P1','D']); print((J.set_index('b')>8).groupby('b').mean().round(3)); print(J.groupby('b').median().round(2))
"""old shuffled test for P1 and D, paired, fresh histories"""
E=lambda x,ge:100*Y*((ge+x).mean()/(ge+x).std()-ge.mean()/ge.std())*ge.std()
for b in 'BC':
    for s in range(34000,38500):
        r=lab.world(b,'none',s)[0]; g,w,f,u,c,_=r; ge=g-w*f; on=np.flatnonzero(w>0); p=np.random.default_rng(s).permutation(on); q=[x.copy() for x in r]; q[0][on]=(ge[p]/w[p])*w[on]+w[on]*f[on]; g2=q[0]-w*f
        M.append((b,-E(soft2.run(q,**P1)[0],g2),-E(soft2.run(q,dl=1,**P1)[0],g2)))
M=pd.DataFrame(M,columns=['b','P1','D']); M['less']=M.D-M.P1; print(M.groupby('b').agg(['mean','sem']).round(4).to_string()); M.groupby('b').agg(['mean','sem']).round(4).to_csv(H2+'/out/shuffled_old_test_D.csv')
