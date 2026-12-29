"""root of the small steady losses: how much size D2 holds against X1 when blows fall, and which of its days pay (a01, a05, a07); share of time that the rest is ever switched on in the training families"""
from adversary import *; from run_adv import O
for w in(WORLDS[0],WORLDS[3],WORLDS[4],WORLDS[10],*O):
    Z=[]
    for h in range(100):
        M,x=make(w,h); c={}; a=held2=btcx(M)[0].reshape(-1,4).mean(1); v=lambda **o:btcx(M,**o)[0].reshape(-1,4).mean(1); d2=v(looks=L5,NS=1.); h2=v(looks=L5); m=(M.p[24::24]/M.p[:-1:24]-1)[:DT]; s=[t for t in x.get('seen',[]) if S0<=t<DT-10]
        z=[np.mean([q[t] for t in s]) if s else np.nan for q in(a,h2,d2)]; ex=np.zeros(DT,bool); ex[S0:]=(d2[S0:]>h2[S0:]+.03); e=(d2-h2)*m*50; Z.append(z+[a[S0:].mean(),h2[S0:].mean(),d2[S0:].mean(),e[S0:].sum()/3,100*ex.mean()*DT/N3,100*(m[ex].mean() if ex.any() else 0)])
    print(w,dict(zip('at_blow_X1 at_blow_5len at_blow_D2 mean_X1 mean_5len mean_D2 extra_size_pts_a_year extra_days% move_on_extra_days%'.split(),np.array(pd.DataFrame(Z).mean()).round(3))))
n=0
for w in scen.STRESS[::1]:
    k=np.mean([(scen.make(w,h,31001)[0].kd[S0:]<-.01).sum()/3 for h in range(12)]); n+=k; print(w[:22],round(k,2),end=' | ')
