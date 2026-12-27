"""Projections at the agreed level. usage: proj2.py <case>. Same simulator, unchanged; writes out/p2_<case>.csv"""
import sys,os; case=sys.argv[1]; HERE='/home/user/mint/research/round4/'; sys.path.insert(0,HERE+'final/code'); os.chdir(HERE+'final/code')
from sim import *
M=world(); I=allin(M); S=shapes(M,I); P=past(M,I,share9=.58); LS=losses(P)
W_['9']=dict(L=.58,cheap=.58); W_['3o']=dict(C=.6,res=.2,crash=1); W_['4o']=dict(L=.9,crash=1); W_['3p']=dict(C=.6,res=.2,crash=1,ins=.1)
N=['1','2','3','3b','4','5','6','7a','7b','8','9','3o','3p','4o']; FL=[FLOOR.get(n,0) for n in N]; W=[W_[n] for n in N]
for n,o in(('7a','5'),('7b','5'),('3o','3'),('3p','3b'),('4o','4')): LS[n]=LS[o]
EL=np.array([LS[n] for n in N]); qs=(.05,.1,.25,.5,.75,.9,.95)
C={'central':dict(mid=14,sd=5.8,B=20000),'stress':dict(mid=14,sd=5.8,B=12000,doubts=True,fail=True),'fail':dict(mid=14,sd=5.8,B=12000,fail=True),'low':dict(mid=7,sd=0,B=6000),'high':dict(mid=21,sd=0,B=6000),'mid':dict(mid=14,sd=0,B=6000)}[case]
o=run(S,W,FL=FL,EL=EL if C.get('fail') else None,**C); R=[]
for n,x in zip(N,o):
    for h,a,b in(('5.5',0,1),('10',2,3)): R.append(dict(case=case,id=n,horizon=h,**{f'ret{int(100*q)}':np.quantile(x[:,a],q) for q in qs},**{f'fall{int(100*q)}':np.quantile(x[:,b],q) for q in qs},loss=100*(x[:,a]<0).mean(),mean=x[:,a].mean(),over12=100*(x[:,a]>12).mean(),over30=100*(x[:,a]>30).mean(),fallunder10=100*(x[:,b]<10).mean()))
D=pd.DataFrame(R); D.to_csv(HERE+f'explain12/out/p2_{case}.csv',index=False,float_format='%.2f')
