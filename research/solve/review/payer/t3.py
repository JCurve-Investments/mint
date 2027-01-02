from sim2 import *
r=rec()
for nm,kw in {'base':{},'bears hit both halves .9 swing/yr':dict(bd=(.9,.9)),'bears hit Bitcoin half only':dict(bd=(.9,0.)),'both, more bears (1 in 4 years)':dict(bd=(.9,.9),bear=.25)}.items():
  for p in(.10,.14):
    w=W(p,rec=r,**kw);print('##',nm,p,'halves link %.2f'%(w.V[0,1]/(w.V[0,0]*w.V[1,1])**.5),'swing',(np.diag(w.V)[:2]**.5).round(3),'fused fall %.3f yr %.1f'%(w.ref[2],w.ref[3]),flush=True)
    for u in('bg','bgd','fd','fdr','bgdr'):
        q=w.size(u);print('  ',u,q.round(3),'money %.2f'%w.money(q),w.vs(q).round(1),flush=True)
