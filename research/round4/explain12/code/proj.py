"""Low, central and high projections for every candidate, one basis; and the reconciliation of the falls. Uses final/code/sim.py unchanged."""
import sys,os; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); os.chdir('/home/user/mint/research/round4/final/code')
from sim import *
OX='/home/user/mint/research/round4/explain12/out/'
M=world(); I=allin(M); S=shapes(M,I); P=past(M,I,share9=.58); LS=losses(P)
W_['9']=dict(L=.58,cheap=.58); W_['3o']=dict(C=.6,res=.2,crash=1); W_['4o']=dict(L=.9,crash=1)
N=['1','2','3','3b','4','5','6','7a','7b','8','9','3o','4o']; FL=[FLOOR.get(n,0) for n in N]; W=[W_[n] for n in N]
for n in('7a','7b'): LS[n]=LS['5']
LS['3o']=LS['3']; LS['4o']=LS['4']; EL=np.array([LS[n] for n in N]); qs=(.05,.1,.25,.5,.75,.9,.95); R=[]
def rec(o,basis):
    for n,x in zip(N,o):
        for h,a,b in(('5.5',0,1),('10',2,3)): R.append(dict(basis=basis,id=n,horizon=h,**{f'ret{int(100*q)}':np.quantile(x[:,a],q) for q in qs},**{f'fall{int(100*q)}':np.quantile(x[:,b],q) for q in qs},loss=100*(x[:,a]<0).mean(),mean=x[:,a].mean()))
B=6000
for nm,k in (('belief 12 (4.7)',dict(mid=12,sd=4.7)),('belief 14 (4.6)',dict(mid=14,sd=4.6)),('belief 12, all doubts and failures',dict(mid=12,sd=4.7,doubts=True,fail=True)),('true level 8 for certain',dict(mid=8,sd=0)),('true level 12 for certain',dict(mid=12,sd=0)),('true level 15 for certain',dict(mid=15,sd=0)),('true level 0.4: no trend skill',dict(mid=.4,sd=0)),('true level 25 for certain',dict(mid=25,sd=0)),('true level 28.7 for certain',dict(mid=28.7,sd=0))):
    o=run(S,W,FL=FL,EL=EL if 'failures' in nm else None,B=B,**k); rec(o,nm); print(nm,flush=True)
D=pd.DataFrame(R); D.to_csv(OX+'projections.csv',index=False,float_format='%.2f')
pd.set_option('display.width',250,'display.max_columns',30,'display.max_rows',400); print(D[['basis','id','horizon','ret5','ret10','ret50','ret90','ret95','fall10','fall50','fall90','loss']].round(1).to_string())
