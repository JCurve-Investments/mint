import sys;sys.dont_write_bytecode=True
F2='/home/user/w/r/research/grand2/forced2/code/'
if F2 not in sys.path: sys.path.append(F2)
from eng2 import *            # own-copy-free reuse of the audited engine (read only)
R3='/home/user/w/run/r3/crash/';D3='/home/user/w/data/r3/crash/';O3='/home/user/w/r/research/grand3/crash/out/'
UB=json.load(open(DD+'universe.json'))
UO=json.load(open('/home/user/w/data/r2/intraday/universe.json'))
def loadk(k,m):
    if k in 'ab': return load(k,m)
    import replicate as rp
    S,n,Z,t0,a,b=rp.oldZ(m);return S[:n],Z[:n],t0,a,b
def months(k): return [m for m in sorted(UB[k] if k in 'ab' else UO) if m<='2025-06' and (k not in 'ab' or UB[k][m])]
def has(k,m): return os.path.exists((DD+f'{k}_{m}.npy') if k in 'ab' else OLD+m+'.npy')
