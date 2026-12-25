import sw4;from sw4 import *
from stake2 import S2,rate2
R={}
for tag,cs,rt,wt in(('fresh',list(S2),rate2,30),('seen13',list(S),rate,0),('ETH',['ETH'],rate,0)):
    for nm,kw in(('m40',{}),('m40 half reward',dict(half=.5)),('m40 double cost',dict(cost=.003)),('m40 no reward',dict(half=0.)),('m50',dict(w=.5)),('m40 T-bills on margin',dict(mint=1.))):
        A,I=group(cs,rt,wait=wt,**(dict(up=4.,dn=-4.,w=.6)|kw));sw.show_(tag+' '+nm,A,I,R)
        if nm=='m40': A.to_csv(O+f'm40_{tag}.csv');print('liquidations',sum(v['liquidated'] for v in I.values()),'coins above zero',np.mean([v['extra']>0 for v in I.values()]))
json.dump(clean(R),open(OUT+'t2_margin40.json','w'),indent=1)
