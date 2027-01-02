from sim import *
# blind toggles: what drives the free-halves gain in my world
for p in(.10,.14):
  for nm,kw in dict(main={},nobear=dict(bear=0),nofail=dict(fails=False),nojoint=dict(joint=0),sure=dict(sure=True),none=dict(bear=0,fails=False,joint=0),gold45=dict(gold=.045),L45=dict(L=45),L400=dict(L=400)).items():
    W=World(p,**kw);print('##',p,nm,np.round(W.mu,3),'fused med %.4f fall %.3f yr %.1f'%tuple(stats(W.X,[.26,.26,0,0])[k] for k in('med','fall','yr')))
    show(W,W.sized((1,1,0,0)),'free halves');show(W,W.sized((1,1,1,0)),'D3b own');show(W,W.sized((1,1,1,0),cap=.2)*0+np.array([.26,.26,.2,0]),'fused+20% bonds')
    if p==.1: show(W,[.16,.5,.2,0],'D3b stated')
