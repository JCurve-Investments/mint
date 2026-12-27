"""Information map: gross return (bp per unit of position) of every signal by delay and holding time. Daily sums saved per month."""
import sys,numpy as np,time,os
from core import *
Hs=[1,3,6,12,24,48,96];Ds=[0,1,2,6];ST=3
def top(z,q=.1):
    return np.where(z>=.5-q,1.,np.where(z<=-.5+q,-1.,np.nan))
def run(m,plant=None,shuffle=False,tag='',only=None):
    rng=np.random.default_rng(int(m.replace('-','')));S=load(m,plant,rng);sg=signals(S)
    if only: sg={k:v for k,v in sg.items() if only(k)}
    t=np.arange(S.Tc,S.Tc+S.T-103,ST);day=(t-S.Tc)//288;nd=day.max()+1
    PX,cf=S.PX,S.cf
    hold=lambda s,e:PX[e]/PX[s]-1-(cf[e]-cf[s])
    fw={(d,H):hold(t+d,t+d+H) for d in Ds for H in Hs};fr={H:fw[1,H]-fw[1,H].mean(1,keepdims=True)*S.beta for H in Hs}
    # no entry when the entry bar has no trade
    names=list(sg);E=np.full((len(names),2,4,7,nd),np.nan,'f4');G=np.full((len(names),7,4,nd),np.nan,'f4');TO=np.zeros((len(names),2))
    gi=[(S.rank<=10),(S.rank>10)&(S.rank<=30),(S.rank>30)&(S.rank<=60),S.rank>60];cnt=np.bincount(day,minlength=nd)
    ent=S.live[np.minimum(t+1,len(S.live)-1)]
    for a,k in enumerate(names):
        z=xrank(sg[k][t],S.ok[t])
        if shuffle:
            for i in range(len(z)):
                g=np.where(np.isfinite(z[i]))[0];z[i,g]=z[i,rng.permutation(g)]
        for b,zz in enumerate((z,top(z))):
            w=neutral(zz,S.beta)
            for i,d in enumerate(Ds):
                for j,H in enumerate(Hs):
                    e=(w*fw[d,H]).sum(1);E[a,b,i,j]=np.bincount(day,e,nd)/cnt*1e4
            if b==0:
                for g in range(4):
                    ww=w[:,gi[g]];gr=np.abs(ww).sum(1)
                    if gi[g].sum()<4: continue
                    for j,H in enumerate(Hs):
                        e=np.where(gr>0,(ww*fr[H][:,gi[g]]).sum(1)/np.maximum(gr,1e-9),0);G[a,j,g]=np.bincount(day,e,nd)/cnt*1e4
    np.savez_compressed(RUN+f'map{tag}_{m}.npz',names=np.array(names),E=E,G=G);return S
if __name__=='__main__':
    ms=[m for m in sorted(U) if sys.argv[1]<=m<=sys.argv[2]]
    for m in ms:
        if os.path.exists(RUN+f'map_{m}.npz'): continue
        t0=time.time();S=run(m);print(m,S.n,'fixes',S.fix,round(time.time()-t0,1),flush=True)
