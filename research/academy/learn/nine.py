"""The standard's own nine-ability worlds (worlds.py, unchanged) for the unchanged and the corrected learner, seed 81, one process. The correction is patched into a private copy of learner.py."""
import sys,json,shutil,os; sys.dont_write_bytecode=True
import numpy as np
v=sys.argv[1]; n=int(sys.argv[2]); S0='/tmp/ac_learn/research/intelligence'; D=f'/tmp/ac_learn/nine_{v}'; os.makedirs(D,exist_ok=True)
for f in('core','learner','stream','walk','worlds'): shutil.copy(f'{S0}/{f}.py',D)
if v=='after':
    t=open(D+'/learner.py').read()
    for a,b in (('loss=.02, ','loss=.05, '),('        L["n"] += 1\n','        gm = .5 ** (1 / (2.5 * S["ppy"])); L["n"] *= gm; L["s"] *= gm; L["q"] *= gm; L["n"] += 1\n'),('L["tg"] += x * (S["size"] - 1) / m','L["tg"] += e * (S["size"] - 1) / m')): assert t.count(a)==1,a; t=t.replace(a,b)
    open(D+'/learner.py','w').write(t)
sys.path.insert(0,D); import worlds as Wd,stream,learner as L; assert L.__file__.startswith(D); Wd.SEED=81; Wd.start((S0+'/data/btc_past.json',S0+'/data/gold_past.json')); Wd.REAL=Wd.REALS['btc']
if v=='after':                                                   # the patched original and the numba copy must agree
    import walk as W; from importlib import util
    s=util.spec_from_file_location('jl',__file__.rsplit('/',1)[0]+'/jl.py'); jl=util.module_from_spec(s); s.loader.exec_module(jl); r=Wd.base(np.random.default_rng(5)); Wd.plant(r,'weak/less',10); a=W.walk(r,365)[1]; b=jl.run(jl.arr(r),half=2.5,eqloss=1,loss=.05)[1]; print('largest size gap, patched original against copy',abs(a-b).max(),'share altered',(a!=1).mean())
J=dict(nothing=('nothing',0),planted20=('planted',20),planted5=('planted',5),planted1=('planted',1),good5=('good',5),turns10=('turns',10),dies30=('dies',30),dies0=('dies',0),halves=('halves',0),honest=('honest',0),gold20=('gold planted',20),goldturns=('gold turns',10)); o={}
for k,(a,p) in J.items():
    R=[Wd.one((a,p,s)) for s in range(n*(3 if k=='honest' else 1))]; m=lambda f:float(np.mean([x[f] for x in R]))
    if k=='honest': z=[(x['said'],x['truth']>0) for x in R]; f=lambda a,b:[len(q:=[t for s,t in z if a<=s<b]),float(np.mean(q)) if q else None]; o[k]=dict(over75=f(.75,1.1),under25=f(0,.25))
    else: o[k]=dict(on5=m('on5'),on10=m('on10'),even=m('even'),confirmed=float(np.mean([x['confirmed']>0 for x in R])),undone4=float(np.mean([x['undone'] is not None and x['undone']<=14 for x in R if x['on10']] or [0])),warned4=float(np.mean([x['start2'] is not None and x['start2']<=14 for x in R])),false_dead20=20*m('false_dead'),thin=m('thin'))
    print(v,k,o[k],flush=True)
json.dump(o,open(__file__.rsplit('/',1)[0]+f'/out/nine_{v}.json','w'),indent=1)
