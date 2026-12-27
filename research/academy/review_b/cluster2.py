import pandas as pd,numpy as np
D=pd.concat([pd.read_csv(f'/tmp/ac_review_b/cl{i}.csv') for i in(0,1)]); f=D.groupby(['name','family','world','g','h']).eq.mean().groupby(['name','family','g','h']).mean().groupby(['name','g','h']).mean().unstack(0)
nf=D.groupby('family').world.nunique(); 
v=D.groupby(['name','family','world','g']).eq.var().reset_index()
print('40 histories; se x sqrt(40/120) for the study size')
for m in f:
    q=f[m]; within=np.mean([q[g].var(ddof=1) for g in(1,2)]); z=v[v.name==m]; naive=(sum(z['eq']/20/4/z['family'].map(nf)**2/100))**.5
    print(m,'mean',round(q.mean(),3),'by g',q.groupby('g').mean().round(2).tolist(),'| naive se',round(naive,3),'| clustered se',round((within/40)**.5,3),'| at study size',round((within/120)**.5,3))
