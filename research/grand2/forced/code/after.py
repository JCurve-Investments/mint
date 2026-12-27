"""After the final look (clues only): resting orders so small that all of them together are the cap; fit with MINT; capacity; months idle."""
from final import *;from final import PARTS
R={}
for lab,a,b in PARTS:
    S0,E0=pd.Timestamp(a+'-01'),pd.Period(b).end_time.floor('D');print('\n==',lab);R[lab]={}
    for v in('A0.05|br25live','A0.08|br25live'):
        g=get(v,'half4h',a=a,b=b)
        for w in(.001,.002,.003):
            for mu in(1,2):
                k,s,mx=book2(g,rest(g,mu),w,9.,S0,E0);show(f'{v} resting {100*w:.1f}% each, never cancelled, cost x{mu}, peak {mx:.2f}',s,k);R[lab][f'{v} rest {w} x{mu}']=dict(stat(s,k),peak=mx)
        for w,cap in((.002,.1),(.005,.1)): k,s,mx=book2(g,rest(g),w,cap,S0,E0);show(f'{v} resting {100*w:.1f}%, cap seen at minute start, peak {mx:.2f}',s,k)
        rn=np.random.default_rng(4);q=g[(rest(g)<0)|(rn.random(len(g))>.3)];k,s,mx=book2(q,rest(q),.002,9.,S0,E0);show(f'{v} resting .2%, 30% of winners missed',s,k)
        c=g.late*0+rest(g)-0;f=100*pd.DataFrame(dict(day=g.ts//86400000,first=g.mark,later=g.raw-g.mark)).groupby('day').mean().mean();print('   price gain % a fill day: inside the fill minute',round(f['first'],2),' afterwards',round(f['later'],2))
json.dump(R,open(OUT+'after.json','w'),indent=1,default=float)
