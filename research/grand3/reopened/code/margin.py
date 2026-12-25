"""After the look, seen data: does more margin cure T3? The same rule with a smaller coin part."""
from fund import *
x=pairs();L30=learner30();new=[c for c in x['c'] if c not in L30 and x['mem'][c].any()];X={}
for sz in(.75,.6,.5,.4):
    y,on,hit,_,_=run(x,new,'L',sz=sz);X[f'{sz:.0%} coin']=dict(mean(y[A:]),margins_dry=int(hit[A:].values.sum()),doubled=mean(run(x,new,'L',sz=sz,kc=2.)[0][A:])['pts'])
json.dump(X,open(O+'margin.json','w'),indent=1);print(json.dumps(X))
