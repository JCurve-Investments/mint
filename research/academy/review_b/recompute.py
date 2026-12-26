import pandas as pd,numpy as np
D='/home/user/mint/research/academy/out/'
def L(f): return pd.read_csv(D+f)
for f in('level1_7001.csv','hidden_1.csv'):
    d=L(f); d['name']=d.name.astype(str); print(f,d.world.nunique(),'worlds',d.groupby('family').world.nunique().to_dict(),'n',d.n.unique())
    for c in('ret','fall_med'):
        t=d[d.name.isin(list('123456'))].groupby(['family','name'])[c].mean().unstack(); t.loc['MEAN of families']=t.mean(); print(c);print(t.round(1).to_string())
def se(d,names,tag):
    print('\n'+tag); w=d.groupby(['name','family','world']).agg(q=('eq','mean'),e=('eq_err',lambda x:(x**2).sum()**.5/len(x))).reset_index()
    rng=np.random.default_rng(0)
    for n in names:
        q=w[w.name==n]; g=q.groupby('family'); m=g.q.mean(); k=g.size(); F=len(m); core=~m.index.isin(['neutral'])
        hist=(sum((x.e**2).sum()/len(x)**2 for _,x in g))**.5/F
        # by world within family (pooled variance for single-world families)
        pv=sum(((x.q-x.q.mean())**2).sum() for _,x in g)/max(len(q)-F,1); wse=(sum(pv/kk for kk in k))**.5/F
        fse=m.std(ddof=1)/F**.5
        print(f'{n:4s} mean {m.mean():+.3f} | se history {hist:.3f} | world(within fam) {wse:.3f} | family {fse:.3f} | t_fam {m.mean()/fse:+.1f} | world mean {q.q.mean():+.3f} median {q.q.median():+.3f} se {q.q.std()/len(q)**.5:.3f} | worlds>0 {(q.q>0).mean():.2f} | worst fam {m.idxmin()} {m.min():+.2f} best {m.idxmax()} {m.max():+.2f}')
C=['2','N2','T1','E1','EN','OP','GC','G1','G2','G3']
h=L('hidden_1.csv');h['name']=h.name.astype(str);se(h,C[1:],'HIDDEN')
d=L('dev_8001.csv');d['name']=d.name.astype(str);se(d,C[1:],'DEV')
l=L('level1_7001.csv');l['name']=l.name.astype(str);se(l,[x for x in l.name.unique() if x not in'123456'],'LEVEL1')
d=L('level2_8501.csv');d['name']=d.name.astype(str);se(d,[x for x in d.name.unique() if x not in list('123456')],'LEVEL2')
w=d.groupby(['name','family','world']).eq.mean().unstack(0)
for v,s in {'2':'BEO','3':'BE','4':'BEO','6':'EO'}.items():
    i=w['R'+v]-sum(w[v+k] for k in s); m=i.groupby('family').mean(); print('interaction R'+v,round(m.mean(),3),'se fam',round(m.std()/len(m)**.5,3))
