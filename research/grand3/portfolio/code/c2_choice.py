from designs import *; import json
z='2021-12-31'; w=shrunk(risk=.082); print('weights',w,{b:shrunk(by=b) for b in(.25,.75)},{r:shrunk(risk=r) for r in(.07,.13)}); O=build(w)
f=lambda x:[stats(x[a:z]) for a in('2018-07','2020')]
for k,v in {**RIV,'CORE':CORE,'GROWTH':GROWTH,**O}.items(): print(f'{k:20s}',f(v))
print({k:versus(v[:z],RIV['MINT + 200-day'][:z],falls=False) for k,v in {'CORE':CORE,'GROWTH':GROWTH,**O}.items()})
for L in(.06,.08,.10):
    for win in(90,180,365,0): x,s=control(GROWTH[:z],L,win); print('control',L,win,stats(x),round(s.mean(),2),versus(x,RIV['MINT + 200-day'],falls=False,B=300))
u=shared(M2,W1)[1]; print('ready dollars',u['2020':z].mean(),(u['2020':z]<.0999).mean())
