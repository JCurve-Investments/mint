"""python3 -B profile.py <histories a world>: lengths of planned phases, and how a phase's planned move lies inside it (first third, against one third if even)"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/exam4']; import exam4,numpy as np,ast
if __name__=='__main__':
    n=int(sys.argv[1]); L=[]
    for w in exam4.WORLDS:
        for h in range(n): o,_=exam4.history(w,h); L+=[b-a for a,b,x in o.plan]
    L=np.array(L); print('planned phases',len(L),'quantiles 1,10,25,50,75,90,99 %:',np.quantile(L,[.01,.1,.25,.5,.75,.9,.99])); e=[1,5,9,16,28,50,90,160,280,401,1200]; print('share by band',dict(zip([f'{a}-{b-1}' for a,b in zip(e,e[1:])],(np.histogram(L,e)[0]/len(L)).round(3))))
    g=np.random.default_rng(1); F=np.array([exam4.prof(g,90)[:30].sum() for _ in range(20000)]); print('planned move in the first third: mean',F.mean().round(3),'1in10',np.quantile(F,.1).round(2),'9in10',np.quantile(F,.9).round(2))
    a,b=g.uniform(-.45,1.6,(2,20000)); u=(np.arange(90)+.5)/90; p=u**a[:,None]*(1-u)**b[:,None]; F=(p[:,:30].sum(1)/p.sum(1)); print('a story\'s move in the first third (N): mean',F.mean().round(3),'1in10',np.quantile(F,.1).round(2),'9in10',np.quantile(F,.9).round(2))
