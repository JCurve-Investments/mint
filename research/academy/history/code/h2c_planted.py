import sys; src=open('/home/user/mint/research/academy/history/code/h2.py').read().split("    big=P>=5")[0].replace("RE=run(Xe.values,P,P,wgt,e,names,perm,'entry')","pass"); sys.path.insert(0,'/home/user/mint/research/academy/history/code'); sys.argv=['x','6']; exec(src)
rk=pd.Series(P).rank().values/len(P); 
for noise in (.3,.6,1.,1.5):
    hit=[];sks=[]
    for t in range(40):
        x=(rk+noise*rng.normal(size=len(P)))[:,None]; s0=score(learn(x,P,e),P,wgt); N=[score(learn(x[rng.permutation(len(P))],P,e),P,wgt)[3][0] for _ in range(100)]; hit.append(np.mean(np.array(N)>=s0[3][0])<.05); sks.append(s0[3][0])
    print('planted noise',noise,'link',round(1/(1+12*noise**2)**.5,2),'mean skill',np.mean(sks).round(2),'found',np.mean(hit))
