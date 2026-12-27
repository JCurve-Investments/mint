import pandas as pd,numpy as np,json
W='/home/user/w/run/r3/smallbook/';r=pd.concat([pd.read_parquet(W+f'partial_{i}.parquet') for i in(0,1)]);J=[json.load(open(W+f'partial_{i}.json')) for i in(0,1)];Y=4+11/12;O={}
r['d']=r.t//1440;tb=2.64
for A in(10000,100000):
    for v in J[0]:
        a,L,c=eval(v);n=sum(j[v][0] for j in J)/Y;aw=1-sum(j[v][1] for j in J)/sum(j[v][2] for j in J) if a<1 else 0;x=r[r.v==v];amt=np.minimum(.005*A,.5*x.flow)/A;g=100*(amt*x.net);days=g.groupby(x.d).sum();inc=g.sum()/Y;se=days.std()*len(days)**.5/Y;intr=.10*(1-a)*aw*tb;cost=.10*(1-a)*n*.2 if a<1 else 0;s22=g[x.m>='2022-01'].sum()/3.5
        O[f'${A} ready {a:.0%}, rest after {L} min, call at {c:.0%}']=dict(income=round(inc,2),se=round(se,2),since_2022=round(s22,2),fills=len(x),calls_a_year=round(n),interest_kept=round(intr,2),moving_cost=round(cost,2),net=round(inc+intr-cost,2));print(A,v,O[f'${A} ready {a:.0%}, rest after {L} min, call at {c:.0%}'])
json.dump(O,open('/home/user/w/r/research/grand3/smallbook/out/partial.json','w'),indent=1)
