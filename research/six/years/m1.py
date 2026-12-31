from sim import *
X=load(); W=World(X); R=[]
C={'fused 100%':(.5,.5),'Bitcoin half alone':(1,0),'gold half alone':(0,1)}|{f'fused {int(100*s)}%':(s/2,s/2) for s in(.85,.7,.55,.4,.25,.1)}
for T in(.02,.04,.05):
    for n,(a,b) in C.items():
        for full in(False,True):
            if full and T!=.04: continue
            R.append(dict(form=n,T=100*T,case='full' if full else 'central',**show(stats(W.run(a,b,T=T,full=full)))))
D=pd.DataFrame(R).round(1); D.to_csv('out_measure.csv',index=False); print(D.to_string())
