from sim2 import *;import time
print('columns: median fall%, years; mean-growth fall%, years')
for p in(.10,.14):
    t=time.time();w=W(p,rec=rec());print('PLAN',p,'mu',w.mu.round(3),'realised mean',w.m.round(3),'swing',np.diag(w.V).round(4)**.5,'link halves',round(w.V[0,1]/(w.V[0,0]*w.V[1,1])**.5,2),'fused .52',w.ref.round(4),flush=True)
    for u in('bg','bgd','fd','fdr','bgr','bgdr'):
        q=w.size(u);print(u,q.round(3),'money %.2f'%w.money(q),'vs fused',w.vs(q).round(1),'R %.2f'%(w.m@q/(q@w.V@q)**.5),flush=True)
    print('stated .16/.5/.2',w.vs([.16,.5,.2]).round(1),time.time()-t)
