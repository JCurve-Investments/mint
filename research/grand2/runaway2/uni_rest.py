"""The other two thirds of ranks 101-300 for the look months (fetched only; no outcome computed here)."""
import pandas as pd,json,sys,os
sys.path.insert(0,'/home/user/w/r/research/grand2/forced2/code')
from dl import *
D2='/home/user/w/data/r2/runaway2/';d=pd.read_parquet(DD+'spot1d.parquet')
for p in pd.period_range(sys.argv[1],sys.argv[2],freq='M'):
    m=str(p);f=D2+'e_'+m
    if os.path.exists(f+'.npy'): continue
    x=d[(d.m==str(p-1))&(d.days>=20)].sort_values('qv',ascending=False).reset_index(drop=True);u=[(s,float(q),i+1) for i,(s,q) in enumerate(zip(x.sym,x.qv)) if 101<=i+1<=300 and (i-100)%3!=0]
    S=[a[0] for a in u];t0,T=month_t0(m);A=np.full((len(S),T,6),np.nan,'f4')
    with ThreadPoolExecutor(8) as ex:
        for i,o in enumerate(ex.map(one,[('b',s,m) for s in S])): A[i]=o
    json.dump(dict(syms=S,rank=[a[2] for a in u],qv=[a[1] for a in u],t0=t0,miss=[s for i,s in enumerate(S) if np.isnan(A[i,:,3]).all()]),open(f+'.json','w'));np.save(f+'.npy',A);print(m,len(S),time.strftime('%X'),flush=True)
