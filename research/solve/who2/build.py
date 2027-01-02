"""usage: build.py out.npz last_day rate [shuffle_after]. Past only; one call a day."""
import sys,os,ctypes as C,numpy as np,datetime as dt,time
out,last,rate=sys.argv[1],sys.argv[2],float(sys.argv[3]); shuf=sys.argv[4] if len(sys.argv)>4 else None
assert last<'2025-07-01'
NUL=int(os.environ['NUL'])
L=C.CDLL('/tmp/who2/build.so'); P=np.ctypeslib.ndpointer
L.init.argtypes=[C.c_int,C.c_int,C.c_double,C.c_uint64]
L.day.argtypes=[C.c_int,C.c_uint64,P('u8'),P('f4'),P('u8'),P('u8'),C.c_uint64,P('u8'),P('f4'),P('u8'),P('u8'),P('f8')]
L.init(28,26,rate,NUL)
d=dt.date(2009,1,3); N=(dt.date.fromisoformat(last)-d).days+1; R=np.zeros((N,60)); t=time.time()
D=[str(d+dt.timedelta(i)) for i in range(N)]; F=list(D)
if shuf:
    j=next(i for i in range(N) if D[i]>shuf); r=np.random.default_rng(1).permutation(np.arange(j,N)); F[j:]=[D[i] for i in r]
g=lambda z,k,ty:np.ascontiguousarray(z[k]).astype(ty,copy=False)
for i in range(N):
    f=f'/tmp/chain/x/{F[i]}.npz'
    if not os.path.exists(f): continue
    z=np.load(f)
    if 'ok' not in z.files: continue
    a=[g(z,'ok','u8'),g(z,'ov','f4'),g(z,'oa','u8'),g(z,'ot','u8')]; b=[g(z,'ik','u8'),g(z,'iv','f4'),g(z,'ia','u8'),g(z,'it','u8')]
    r=np.zeros(60); L.day(i,len(a[0]),*a,len(b[0]),*b,r); r[55]=len(z['tk']); R[i]=r
    if i%100==0:
        print(D[i],round(time.time()-t),'hubs',int(r[48]),'addr M',round(r[49]/1e6,1),'own M',round(r[50]/1e6,1),'top',round(r[51]),'del',round(r[:11].sum()),flush=True); np.savez(out,D=np.array(D),R=R)
np.savez(out,D=np.array(D),R=R); print('done',time.time()-t)
