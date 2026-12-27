"""usage: dl_b.py FROM TO"""
import sys;sys.path.insert(0,'/home/user/w/r/research/grand2/forced2/code')
from dl import *
D2='/home/user/w/data/r2/runaway2/'
U=json.load(open(D2+'uni_b.json'))
for m in sorted(U):
    f=D2+'c_'+m
    if not sys.argv[1]<=m<=sys.argv[2] or os.path.exists(f+'.npy'): continue
    S=[u[0] for u in U[m]];t0,T=month_t0(m);A=np.full((len(S),T,6),np.nan,'f4')
    with ThreadPoolExecutor(8) as ex:
        for i,o in enumerate(ex.map(one,[('b',s,m) for s in S])): A[i]=o
    json.dump(dict(syms=S,rank=[u[2] for u in U[m]],qv=[u[1] for u in U[m]],t0=t0,miss=[s for i,s in enumerate(S) if np.isnan(A[i,:,3]).all()]),open(f+'.json','w'));np.save(f+'.npy',A);print(m,len(S),time.strftime('%X'),flush=True)
