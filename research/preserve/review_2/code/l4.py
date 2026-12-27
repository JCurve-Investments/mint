import os,sys; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nbl'; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/preserve/learn2')
from two import *
lab.ready(); S=P1|dict(dl=1)
for b in 'AC':
    o=[]
    for s in range(24000,24100):
        r=lab.world(b,'none',s)[0]; E=100*soft2.run(r,**S)[4]; d=np.abs(np.diff(E,axis=0)); j,k=np.unravel_index(d.argmax(),d.shape); held=int((r[1][:j]>0).sum()); act=int((r[4][:j,k]&(r[1][:j]>0)).sum()); o.append((round(d.max(),1),j,held,act,round(E[j,k],1),round(E[j+1,k],1)))
    o.sort(reverse=True); print(b,'jump,row,held days,acting days,before,after',o[:5])
# one-day odds between two sizes, from the update formula
e,v=.05,4e-4; f=lambda a:max(-1,min(1,(e*a-.5*a*a)/v)); print('largest one-day odds change between two sizes',np.exp(f(.02)-f(-.02)))
g=R1[0]; i=list(RD).index(pd.Timestamp('2024-08-07')); print([(str(RD[j].date()),round(100*g[j],2)) for j in range(i-3,i+2)])
# ---------- lesson sizes: own estimates, before and after cost
G=jl0.arr([z for z in jl0.reals()['gold'] if z['date']<='2025-06-30']); rng=np.random.default_rng(11)
def est(r,k,ppy,cost,B=1000,blk=90):
    g,w,f,u=r[:4]; ge=g-w*f; x=aw.follow(np.where(r[4][:,k],.5,1.),g,w,f,u*cost); n_=len(g)
    def e(i): t=(ge+x)[i]; y=ge[i]; return 100*ppy*(t.mean()/t.std()-y.mean()/y.std())*y.std()
    z=[]
    for _ in range(B): st=rng.integers(0,n_,n_//blk+1); i=((st[:,None]+np.arange(blk))%n_).ravel()[:n_]; z.append(e(i))
    return e(slice(None)),np.std(z)
from math import log
for cost in (1.,0.):
    T={nm:[est(r,k,p,cost) for k in range(4)] for nm,r,p in (('btc v6',R6,365),('btc Best',R1,365),('gold',G,252))}
    for nm,q in T.items(): print('cost' if cost else 'no cost',nm,[f'{a:+.2f} ({b:.2f})' for a,b in q])
    for sel in (['btc v6','gold'],['btc v6'],['btc Best'],['gold']):
        z=[x for s in sel for x in T[s]]; t=np.arange(0,12,.05); ll=np.array([-.5*sum(log(e*e+a*a)+m*m/(e*e+a*a) for m,e in z) for a in t]); ll-=ll.max(); up=lambda c:round(t[ll>-c].max(),2); lr=np.exp(ll); post=lr/lr.sum(); print('   spread',sel,'most likely',round(t[ll.argmax()],2),'upper 1.35/1.92:',up(1.35),up(1.92),'| flat-prior mean',round((post*t).sum(),2),'chance over 1.8:',round(post[t>1.8].sum(),2))
