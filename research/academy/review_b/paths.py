"""look at paths; and count how often version 6's own book crosses the brake"""
import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/mint/research/academy','/home/user/mint/research/academy/hidden_bank']
from base import *; import worlds,bank
def brakes(M):
    p=M.p[::24][:-1]; v=eng.evol(p); s=np.zeros(DT); s[30:]=p[30:]/p[:-30]-1; H,B=book(p,s,v,roll(p,200),.4,365.,True,True,False,tuple(float(OPT[k]) for k in OK)); return int((np.diff(B[S0:].astype(int))==1).sum()),100*B[S0:].mean()
for w in('neutral','brake_edge','sober','bear_gradual','wild_flat','endless_false_trends'):
    z=np.array([brakes(worlds.make(w,g,h)[0]) for g in(1,2) for h in range(12)]); print('train',w,'brake switched on per 3y',z[:,0].mean().round(1),'% of days braked',z[:,1].mean().round(0))
for w in('neutral','brake_trap'): z=np.array([brakes(bank.make(w,h)[0]) for h in range(24)]); print('hidden',w,z[:,0].mean().round(1),z[:,1].mean().round(0))
# do scripted totals survive? and what the name promises
def P(M): return M.p[24*S0::24]
for w,f in(('endless_false_trends',lambda M,x:P(M)[-1]/P(M)[0]),('bear_deep',lambda M,x:P(M)[-1]/P(M)[0]),('squeeze',lambda M,x:P(M)[-1]/P(M)[0]),('flash_crash',lambda M,x:(M.L.reshape(-1,24).min(1)/M.p[:-1:24]-1)[S0:].min()),('funding_reversal',lambda M,x:(x['fund'][S0:]<-.2).mean()),('rally_after_exit',lambda M,x:np.diff(np.log(P(M))).max()),('crash_after_entry',lambda M,x:np.diff(np.log(P(M))).min()),('correlated',lambda M,x:0)):
    print(w,np.round([f(*worlds.make(w,g,h)) for g in(1,2) for h in range(4)],2))
r=RD_=gen.RD; b=gen.hR.sum(1); import types
Mr=gen.REAL; z=[]
p=Mr.p[::24][:-1]; v=eng.evol(p); q=np.zeros(len(p)); q[30:]=p[30:]/p[:-30]-1; H,B=book(p,q,v,roll(p,200),.4,365.,True,True,False,tuple(float(OPT[k]) for k in OK)); a=gen.a0; Y=(len(p)-a)/365; print('real 2020-25 brake on per 3y',3*(np.diff(B[a:].astype(int))==1).sum()/Y,'% braked',100*B[a:].mean())
import zlib,struct
L=[('t',w) for w in 'neutral false_breakouts stagnation bubble flash_crash bear_norecovery v_shape no_warning many_cycles slow_recovery brake_edge rally_after_exit endless_false_trends signal_dies false_dawn weaker_trend'.split()]+[('h',w) for w in 'cascades v_w_rebounds orbit_200 brake_trap no_recovery falling_knives false_breakouts regime_changes'.split()]
W,Hh=300,190; I=np.full((6*Hh,4*W,3),255,np.uint8); C=[(200,30,30),(30,80,200),(20,140,60)]
for i,(k,w) in enumerate(L):
    y0,x0=i//4*Hh,i%4*W; I[y0,x0:x0+W]=0; I[y0:y0+Hh,x0]=0; Q=[np.log(P((worlds.make(w,1+h%2,h) if k=='t' else bank.make(w,h))[0])) for h in range(3)]; Q=[q-q[0] for q in Q]; lo,hi=min(q.min() for q in Q),max(q.max() for q in Q); print(i,k,w,'range x%.2f to x%.1f'%(np.exp(lo),np.exp(hi)))
    for q,c in zip(Q,C):
        X=x0+5+(np.linspace(0,1,len(q)*8)*(W-10)).astype(int); Yy=y0+Hh-5-((np.interp(np.linspace(0,len(q)-1,len(q)*8),np.arange(len(q)),q)-lo)/(hi-lo)*(Hh-10)).astype(int); I[Yy,X]=c
raw=b''.join(b'\0'+I[y].tobytes() for y in range(I.shape[0])); ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); open('/tmp/ac_review_b/paths.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',I.shape[1],I.shape[0],8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
