"""after the exam, description only: size by swing by period; floor with a tighter cushion"""
import sys; sys.argv=['x','y']
from learner2 import *; from floor import *; import warnings; warnings.filterwarnings('ignore')
S,QL,LO=pickle.load(open(W+'exam.pkl','rb')); r=S['4 size by swing against random sizes']['B']; WT=dict(us=1.,abroad=1.,other=1.,pre=.5,coin2=.1)
def p(r,key,a,b,kinds,wt): x=pool(r,key,kinds,wt,slice((a-1920)*2,(b-1920)*2)); return f'{x[0]:+.2f} ({x[1]:.2f})'
K=('us','abroad','other','pre','coin2')
for a,b in((1962,1985),(1985,1995),(1995,2003),(2003,2013),(2013,2019),(2019,2026)): print('unread markets',a,b-1,'skill',p(r,'g',a,b,K,WT),'after costs',p(r,'n',a,b,K,WT),{k:p([x for x in r if x[0]==k],'g',a,b,(k,),None) for k in K if sum(x[1][(a-1920)*2:(b-1920)*2].sum() for x in r if x[0]==k)>20})
try:
    R=pickle.load(open('/tmp/panel_res.pkl','rb')); q=[]
    for m,f,y,O in R:
        d=O.get('P2 size by swing')
        if d: z=lambda x:np.r_[np.zeros(130),x]; q.append((f,z(y),dict(g=z(d['a']-d['r']),n=z(d['n1']))))
    for a,b in((1985,1995),(1995,2003),(2003,2013),(2013,2019),(2019,2026)): print('doors markets (seen)',a,b-1,'skill',p(q,'g',a,b,FAM,None),'after costs',p(q,'n',a,b,FAM,None),{k:p([x for x in q if x[0]==k],'g',a,b,(k,),None) for k in FAM if sum(x[1][(a-1920)*2:(b-1920)*2].sum() for x in q if x[0]==k)>20})
except Exception as e: print(repr(e))
