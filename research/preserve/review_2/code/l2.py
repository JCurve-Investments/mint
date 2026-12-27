import os,sys; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nbl'; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/preserve/learn2')
from two import *
lab.ready(); S=P1|dict(dl=1); b=sys.argv[1]; N=int(sys.argv[2]); R=[]
def eq(x,ge): t=ge+x; return 100*365*(t.mean()/t.std()-ge.mean()/ge.std())*ge.std()
def first_out(F,a,run_=120):
    c=0
    for j in range(a,len(F)):
        c=c+1 if F[j]<.249 else 0
        if c==run_: return (j-run_+1-a)/365*12
    return 999.
for w in ('none','weak','reversing'):
    for s in range(62000,62000+(2*N if w=='none' else N)):
        r1,r6,h,ci,pts,ch,X=world(b,w,s); g,wt,f,u=r6[:4]; ge=g-wt*f
        q0=jl0.run(r1); F0=np.where(q0[2]==2*ci,(1-q0[5])/.5,0.)
        for nm,m,F,ev in (('today',q0[1],F0,q0[3]),)+tuple((k,q[1],q[2][:,ci],q[3]) for k,q in (('P1',soft.run(r1,**P1)),('D',soft2.run(r1,**S)))):
            d=dict(w=w,seed=s,rule=nm,money=eq(aw.follow(m,g,wt,f,u),ge),used=F[3649]>=.249,proof=bool((ev[:,2]==3).any()) if len(ev) else False)
            if ch: a=int(ch*365); d['late']=first_out(F,a) if F[a]>=.249 else np.nan
            R.append(d)
D=pd.DataFrame(R); g=D.groupby(['w','rule']); o=g.agg(money=('money','mean'),err=('money','sem'),used=('used','mean'),proof=('proof','mean'),late=('late','median'),n=('money','size')); print(b); print(o.round(3).to_string())
P=D[D.w=='none'].pivot(index='seed',columns='rule',values='money'); d=P.D-P.P1; print('harm D less P1',round(-d.mean(),3),round(d.sem(),3)); D.to_pickle(f'/tmp/rv2/l2_{b}.pkl')
