import pandas as pd,numpy as np
R={m:pd.read_pickle(f'/tmp/opt/r_{m}.pkl') for m in('spy','qqq','iwm')}; ix=sorted(set().union(*[r.index for r in R.values()])); L=63
def yr(c,gate,a,z,ms=R):
    """points a year at a 2% cap: each day's part 2%/21; days without a part count as zero; mean over markets alive"""
    Q=pd.concat({m:(R[m][c]*(R[m].gate if gate=='in' else ~R[m].gate if gate=='out' else 1)).reindex(ix) for m in ms},axis=1).loc[a:z]; s=Q.mean(axis=1).fillna(0)*2/21*252; n=len(s)//L; b=s.values[-n*L:].reshape(n,L).mean(1); return s.mean(),b.std(ddof=1)/n**.5
f=lambda t:'%+.2f (%.2f)'%t; P=(('2008','2016-12-31'),('2017','2025-06-30'))
T=[]
for c,n in(('A','A strip sold at bid'),('C','A at middle prices'),('Aun','A, no hedge'),('B','B condor, real'),('D0','index formula, cost 0'),('D1','index formula, cost 1')):
    for g in('in','out','all'): T.append(dict(form=n,gate=g,**{a[:4]:f(yr(c,g,a,z)) for a,z in P}))
print(pd.DataFrame(T).to_string(index=False))
for m in R: print(m,{(c,g):f(yr(c,g,*P[1],ms=[m])) for c in 'AB' for g in('in','all')})
W=pd.concat({m:pd.DataFrame(dict(gap_mid=100*(r.V-r.vm),spread=100*(r.vm-r.vb),gap=100*(r.V-r.vb),share=(r.V-r.vb)/r.V,V=100*r.V,imp_real=100*(r.V-r.rv),sold_real=100*(r.vb-r.rv))).groupby(r.index.year).median() for m,r in R.items()})
print(W.groupby(level=1).mean().round(2).to_string()); a=pd.concat(R.values()); print('all: gap share of index, median',((a.V-a.vb)/a.V).median().round(3),'quartiles',((a.V-a.vb)/a.V).quantile([.1,.25,.75,.9]).round(3).tolist())
g=pd.read_csv('/tmp/opt/f/GVZCLS.csv'); g=pd.to_numeric(g.iloc[:,1],errors='coerce').dropna(); print('GVZ median',g.median(),'-> gold cost in points at the same share',round(g.median()*((a.V-a.vb)/a.V).median(),2))
s=pd.concat({m:R[m].A*R[m].gate for m in R},axis=1).mean(axis=1)*2/21; print('by year, gate, A',s.groupby(s.index.year).sum().round(2).to_dict()); print('worst 21 entry days summed',s.rolling(21).sum().min().round(2), s.rolling(21).sum().idxmin())
