import pandas as pd,numpy as np,glob
D=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob('/tmp/in/long_*.pkl'))]); print(D.shape,D.columns.tolist())
D['g']=D.guard_x-D.E1_x*D.guard_sd/D.E1_sd; D['gj']=D.J1_x-D.E1_x*D.J1_sd/D.E1_sd; D['sr']=D.E1_x/D.E1_sd
G=D.groupby('world'); print(G[['g','gj','sr','E1_x','E1_sd','size','minsize','E1_fall','guard_fall']].mean().round(3)); print('pooled g',100*D.g.mean(),100*D.g.sem(),'pooled by world', {w:(round(100*(x.guard_x.mean()-x.E1_x.mean()*x.guard_sd.mean()/x.E1_sd.mean()),2)) for w,x in G})
print('ann SR spread over 10y',D.sr.std(), 'never cut', (D.minsize>.999).mean())
