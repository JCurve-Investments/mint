from sim2 import *
r=rec()
for nm,kw in {'files failures':dict(ff=1),'files failures, L 45':dict(ff=1,L=45),'files fail + bears both, L91':dict(ff=1,L=91,bd=(.9,.9)),'no failures at all':dict(ff=2)}.items():
  for p in(.10,.14):
    w=W(p,rec=r,**kw);print('##',nm,p,'mean',w.m[:2].round(3),'fused fall %.3f yr %.1f'%(w.ref[2],w.ref[3]),flush=True)
    for u in('bg','bgd','bgdr'):
        q=w.size(u);print('  ',u,q.round(3),w.vs(q).round(1),flush=True)
