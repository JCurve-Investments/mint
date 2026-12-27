"""Q2a: the same planner study at the trend strengths the facts ask for (spread 2.5 and 3), which the report left out. Uses decide's own model code from a copy, new settings only."""
import sys; sys.path.insert(0,'/tmp/run/review_b/dec')
from headroom import *; import json
O={}
for K,g,avg,sets in((COIN,'coin',("W",20,1.,.5),[(("W",20,2.),.3),(("W",20,3.),.3),(("W",40,2.),1.),(("W",40,2.5),1.),(("W",40,3.),1.),(("W",80,3.),1.)]),):
    for st,m in sets:
        for seed in(1,2):
            o=one(K,*st,m,avg,seed=seed); O[f'{g} {st} mean {m} seed {seed}']={k:o[k] for k in('mint','mint_no_brake','hold','best','ignorant','best_pts','ignorant_pts')}; print(st,m,seed,{k:round(v,2) for k,v in O[f'{g} {st} mean {m} seed {seed}'].items()},'se',round(o['best_minus_mint'][1],3),flush=True)
json.dump(clean(O),open('/home/user/mint/research/refine/review/b/out/q2a_worlds.json','w'),indent=1)
