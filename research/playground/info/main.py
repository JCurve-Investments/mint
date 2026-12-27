"""python3 -B main.py world share prefixes -> /tmp/pg_info/<world>_<share>.npz ; one row = one future of one prefix"""
from core import *
import hashlib,time
VAR=dict(mint={},f1=dict(f1=1.),f1h=dict(f1=.5),f1d=dict(f1=2.),wait3=dict(wait=3),wait7=dict(wait=7),wait14=dict(wait=14))
CH=[dict(band=-1.,ma=False,brake=1.),dict(ma=False,brake=1.),dict(brake=1.),dict(band=-1.,ma=False),dict(band=-1.)]      # pure; +band; +band+200; other order: +brake; +brake+200
WG=np.array([.02,.05,.1,.15,.2,.25,.3,.35,.4,.45,.5,.55,.6,.65,.7,.75,.8,.85,.9,.95,.98,1.]); EG=np.array([0.,.005,.01,.02,.04,.08])
def paths(world,p,N,seed0=0):
    c=fair(world,p) if world!='N' else 0.; ks=range(4) if world!='N' else (3,)
    for i in range(N):
        rng=np.random.default_rng([ord(world),int(p*100),seed0,i]); P=prefix(rng,i%2==0); v0=mint(P[0])[1][-1]; h=hashlib.md5(b''.join(np.ascontiguousarray(x).tobytes() for x in P)).hexdigest()
        for k in ks: yield i,k,P,v0,h,future(rng,world,k,c,v0)
def run(world,p,N):
    S=spec(world if world!='N' else 'A',fair(world if world!='N' else 'A',p)); rows=[]; B=[]; B0=[]; SS=[]; pre={}; nb=0
    for i,k,P,v0,h,(r,sg,mu,d) in paths(world,p,N):
        q=np.r_[P[0],P[0][-1]*np.cumprod(1+r)]; n=min((d+183)//4*4,HF) if world!='N' else 360; a=PB-1; sl=slice(a,a+n); rr=r[:n]; o=dict(i=i,k=k,d=d/4,move=100*(q[a+n]/q[a]-1),n=n/4)
        key=None
        for nm,kw in VAR.items():
            W,V,TO=mint(q,**kw); g=50*W[sl]*rr; co=50*TO[sl]*(.0008+.02*V[sl]); y=g-co; o[nm]=y.sum(); o[nm+'_c']=co.sum(); dy=y.reshape(-1,4).sum(1); o[nm+'_s']=(dy**2).sum()
            if nm=='mint': y0=y; v=V[sl]
            key=(key or ())+(W[:PB].tobytes(),)
        pure=[(50*mint(q,**kw)[0][sl]*rr) for kw in CH]; F=filt(r[:n],sg[:n],v0,*S); key+=(F[0].tobytes(),h)
        if i in pre: assert pre[i]==hash(key),'a rule differed before the split'; nb+=1
        pre={i:hash(key)}
        T=F[:,0] if k==0 else F[:,3]
        for cf in(.6,.75,.9):
            t=np.flatnonzero(T>=cf); w_=np.flatnonzero(1-T>=cf); t=t[0] if len(t) else -1; w_=w_[0] if len(w_) else 10**6; u=t if t>=0 else n
            o|={f't{cf}':t/4 if t>=0 else np.nan,f'wrong{cf}':w_<u,f'm{cf}':y0[:u].sum(),f'pure{cf}':pure[0][:u].sum()}
        o['gross']=o['mint']+o['mint_c']; o['pure']=pure[0].sum()
        for j in range(1,5): o[f'ch{j}']=pure[j].sum()
        if world!='N':
            b=np.minimum(.4/(v*365**.5),.85); Y=np.zeros((len(WG),len(EG)+1)); Z=Y.copy()
            for x,w in enumerate(WG):
                for z,e in enumerate(EG): y=policy(F,b,rr,v,w,e,1.,.2); Y[x,z]=y.sum(); Z[x,z]=(y.reshape(-1,4).sum(1)**2).sum()
                y=policy(F,b,rr,v,w,0.,0.,-1.); Y[x,-1]=y.sum(); Z[x,-1]=(y.reshape(-1,4).sum(1)**2).sum()
            B.append(Y); SS.append(Z)
        rows.append(o)
    print(world,p,'triples whose rules were bit-identical up to the split:',nb,'checks')
    D=pd.DataFrame(rows); D.to_pickle(f'/tmp/pg_info/{world}_{p}.pkl'); np.savez(f'/tmp/pg_info/{world}_{p}.npz',B=np.array(B),S=np.array(SS))
if __name__=='__main__':
    t=time.time(); run(sys.argv[1],float(sys.argv[2]),int(sys.argv[3])); print(round(time.time()-t),'s')
