"""explains skill.py's daily row: the same forecast judged inside each state (in / out) against the plain next-day move, state means taken off"""
from skill import *
TR=pd.concat([ev(P[m][:'2016-12-31'])['in or out, daily'] for m in P if S[m]=='A' and len(P[m][:'2016-12-31'])>800 and P[m][:'2016-12-31'].xE.std()>0]); X=TR.iloc[:,:-1].values; y=TR.iloc[:,-1].values; mu,sd=X.mean(0),X.std(0)+1e-9; Z=(X-mu)/sd; b=np.linalg.solve(Z.T@Z+np.eye(Z.shape[1])*.02*len(Z),Z.T@(y-y.mean())); print(dict(zip(FA+['h','state'],b.round(4))))
def chk(Ds,a,lab,scale):
    O=[]
    for D in Ds:
        D=D[a:]; 
        if len(D)<300 or D.xE.std()==0: continue
        E=ev(D)['in or out, daily']; D=D.loc[E.index]; p=((E.iloc[:,:-1].values-mu)/sd)@b; on=(D.h0>.01).values; p=np.where(on,-p,p); z=(D.u/D.u.ewm(halflife=20).std().shift(1)).clip(-6,6).values; O.append(pd.DataFrame(dict(p=p,y=z,on=on),index=D.index)[60:])
    A=pd.concat(O).dropna(); o=[]
    for s in(True,False): q=A[A.on==s]; r=lk(q); o.append(f'{"in" if s else "out"} {r[0]:+.3f} ({r[1]:.3f})')
    A['p']-=A.groupby('on').p.transform('mean'); A['y']-=A.groupby('on').y.transform('mean'); r=lk(A); print(lab,'| both, state means off',f'{r[0]:+.3f} ({r[1]:.3f})',*o)
chk([M['btc']],'2019','Bitcoin 2019 on',1); chk([M['btc']],'2015',' Bitcoin all',1); chk([M['gold']],'2017','gold 2017 on',1); chk([M['gold']],'2006',' gold all',1); chk([P[m] for m in P if S[m]=='B'],'2017','UNSEEN 2017 on',1); chk(list(C.values()),'2019','coins 2019 on',1)
