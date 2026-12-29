"""what would it bring to know the kind of market? best of the 13 forms by world, chosen on even histories, scored on odd ones (and the other way round), at the same swing as E1"""
import table5,numpy as np,pandas as pd
D=table5.load('c1',['train','x3','x4']); D=D[~D.name.str.match('E1[kbg]')]; O=[]
for (b,w),g in D.groupby(['bank','world']):
    T=g[g.name=='T'].set_index('h').ret; E=g[g.name=='E1'].set_index('h'); Q={}
    for n,z in g[g.name!='T'].groupby('name'):
        z=z.set_index('h'); f=lambda s: (z.ret[s].mean()-T[s].mean())*E.fall[s].median()/z.fall[s].median()-(E.ret[s].mean()-T[s].mean()); H=np.array(z.index); Q[n]=(f(H[H%2==0]),f(H[H%2==1]))
    Q=pd.DataFrame(Q).T; O.append((b,w,w[0]=='o',Q[1][Q[0].idxmax()],Q[0][Q[1].idxmax()],Q[0].idxmax(),Q[1].idxmax()))
R=pd.DataFrame(O,columns='bank world ord a b na nb'.split()); R['g']=(R.a+R.b)/2; print(R.groupby('ord').g.agg(['mean',lambda x:x.std()/len(x)**.5])); print(pd.concat([R.na,R.nb]).value_counts().to_string())
