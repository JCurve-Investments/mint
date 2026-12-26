"""usage: runall.py a|b [FROM TO] -> fills with both timings and random-time copies"""
from eng2 import *
k=sys.argv[1];FR,TO=(sys.argv+['0','9'])[2:4] if len(sys.argv)>3 else('0','9');os.makedirs(RUN+'fills',exist_ok=True);U=json.load(open(DD+'universe.json'))[k]
for m in sorted(U):
    f=RUN+f'fills/{k}_{m}.parquet'
    if not FR<=m<=TO or os.path.exists(f) or not os.path.exists(DD+f'{k}_{m}.npy') or (m<'2025-06' and not os.path.exists(DD+f'{k}_{pm(m,1)}.npy')): continue
    S,Z,t0,a,b=load(k,m);has=m>='2020-02';C,bo,bc=old(m) if has else(None,)*3
    br=breadth(C if k=='a' else Z[:,:,3]);R=[]
    if not os.path.exists(DD+f'{k}_{pm(m,-1)}.npy') : a+=1440
    jb=S.index('BTCUSDT') if 'BTCUSDT' in S else None;so=ff(Z[jb,:,0]) if jb is not None else None;rng=np.random.default_rng(int(m.replace('-','')))
    for lag in(1,0):
        r=fills(S,Z,t0,a,b,br,lag)
        if r is None: continue
        T=Z.shape[1]-1;t=np.minimum(r.t.values+1,T);x=r.x.values
        r['btc']=bo[x]/bo[t]-1 if has else np.nan;r['btcspot']=so[x]/so[t]-1 if so is not None else np.nan
        for q in range(5):
            u=rng.integers(a,b-300,len(r));v=u+np.maximum(x-t,1);i=r.i.values;v=np.minimum(v,T);r[f'rnd{q}']=Z[i,v,0]/Z[i,u,0]-1-((bo[v]/bo[u]-1) if k=='a' else 0)
        r['lag']=lag;r['nset']=len(S);R.append(r)
    (pd.concat(R,ignore_index=True) if R else pd.DataFrame(dict(lag=[],ts=[]))).to_parquet(f);print(k,m,len(S),'gate minutes',int((br[a:b]>=.25).sum()),'fills',sum(map(len,R)),flush=True)
