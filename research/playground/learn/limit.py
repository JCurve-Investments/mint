"""best achievable with the same doubt as P1 (80% no lesson), eval seeds, weak and none"""
from lab import *
ready(); o=[]
for b in 'ABC':
    bayes(b,world(b,'none',1)[0]); L_,P_,lp=HY[b]; q=np.exp(lp); q[0]=.8; q[1:]*=.2/(q[1:].sum()*4); HY[b]=(L_,P_,np.log(q))
    D=bank(b,range(14100,14350),{},opt=True,kinds=['none','weak','strong']); d=D[D.rule=='best achievable'].groupby('w')[['money','on5','on10','kept']].mean().round(2); d['b']=b; o.append(d.reset_index())
o=pd.concat(o); print(o); o.to_csv(H+'/out/limit.csv',index=False)
