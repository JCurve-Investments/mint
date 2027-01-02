import sys; sys.path[:0]=['/home/user/mint/research/solve/payer','/home/user/mint/research/solve/monthend']
import importlib.util as iu
import numpy as np,pandas as pd,time
t0=time.time(); import world as Wd; from world import World,meas,T,N,D
H='/home/user/mint/research/solve/monthend/'
def engine_daily():
    s=iu.spec_from_file_location('melib',H+'lib.py'); L=iu.module_from_spec(s); s.loader.exec_module(L)
    X=pd.read_pickle('/tmp/me_dl/excess.pkl'); x=X.A30.combine_first(X.A20).combine_first(X.B20).dropna()['1985-12':]; p=L.pos(x.index); f=x.where(p<3,0.); f=f-.0002*((p==2)|(p==0)); f=f['1986':]
    return f.reindex(pd.date_range('1986-01-01','2025-06-30')).fillna(0.)
f=engine_daily(); m=f.resample('ME').sum(); SW=m.std()*12**.5; print('engine, all money: mean %.2f%% a year, swing %.2f%%, reward %.2f'%(1200*m.mean(),100*SW,m.mean()*12/SW)); fv=f.values
g=np.random.default_rng(41); I=(g.integers(0,len(fv),N)[:,None]+np.arange(D))%len(fv); Zr=g.standard_normal(N); J=g.random((N,D),dtype=np.float32)<.1/365
def engine(W,R,link=.1,jump=.06,ontop=False,err=.15,force=None):
    F=(fv-fv.mean()).astype(np.float32)[I]; sdE=W.E.std(); F=F+(link*SW/365**.5/sdE)*(W.E-W.E.mean()); F=F-J*np.float32(jump)
    if not ontop: F=F+np.float32(J.mean()*jump)
    sw=float(F.reshape(N,10,365).sum(2).std()); F=F+((R+err*Zr)*SW/365).astype(np.float32)[:,None]
    e=W.ev; k=np.random.default_rng(5).random(len(e))<1/7; F[e[k,0],e[k,1]]-=.05
    if force: F[:,4*365+200]-=force
    return F,sw
if __name__=='__main__':
    rows=[]
    for plan in(.14,.10):
        W=World(plan); print(plan,{k:round(v,1) for k,v in W.b.items()},'%.0fs'%(time.time()-t0),flush=True)
        for R in(.31,.15,.20,.25,.40,.50,.60,.75):
            F,sw=engine(W,R); k0=Wd.size(W.Sm,R,.1,ss=SW)*.52
            for tag,k in [('formula',k0),('limit .48',min(k0,.48))]+([(f'grid {q}',q) for q in(.2,.35,.48,.7,1.,1.5)] if R==.31 else []): rows+=W.cmp(k*F,tag,plan=plan,R=R,money=round(k,2))
            print(pd.DataFrame(rows[-(16 if R==.31 else 4):]).to_string(index=False),flush=True)
        for nm,kw in dict(jump_on_top=dict(ontop=True),link3=dict(link=.3),bad_year5=dict(force=.123),no_link=dict(link=0.,jump=0.)).items():
            F,sw=engine(W,.31,**kw); k0=Wd.size(W.Sm,.31,.1,ss=SW)*.52; rows+=W.cmp(k0*F,nm,plan=plan,R=.31,money=round(k0,2)); print(pd.DataFrame(rows[-2:]).to_string(index=False),flush=True)
        F,_=engine(W,0.); k0=Wd.size(W.Sm,.31,.1,ss=SW)*.52; x=meas(T/365+.45*W.E+k0*F); print('if it pays nothing, MINT .45 and the same size:',{k:round(v,1) for k,v in x.items()}, 'MINT .45 alone',{k:round(v,1) for k,v in meas(T/365+.45*W.E).items()})
        del W
    pd.DataFrame(rows).to_csv(H+'out_joint.csv',index=False)
