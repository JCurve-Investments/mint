"""best skill here for each decision: ridge on seven price facts, TRAIN to 2016, link on UNSEEN 2017 on. part of the one opening"""
from audit import *; from des import T
T_=pd.Timestamp; P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); FA=[f'x{i}' for i in range(6)]+['own','drv']
def ev(D,f=1.,daily=5):
    O={}
    for nm,(i,d,mo) in dec(D).items():
        n=i.max()+1
        if n<5: continue
        ok=i>=0; y=np.bincount(i[ok],d[ok],n); st=np.full(n,len(i)); np.minimum.at(st,i[ok],np.flatnonzero(ok)); X=D[FA].values[st]; X=np.c_[X,D.h0.values[st]]
        sg=np.where((D.h0.values[st]>.01)[:,None],1.,-1.); 
        if nm=='in or out, daily': X=np.c_[X*sg,sg[:,0]]                      # the alternative changes sign with the state
        else: X=np.c_[X,np.zeros(n)]
        s=y.std(); O[nm]=pd.DataFrame(np.c_[X,y/s],index=D.index[st])
    return O
def lk(a):
    x,y=a.p,a.y; x=x-x.mean(); y=y-y.mean(); q=a.index.year*2+(a.index.month>6); r=(x*y).mean()/(x.std()*y.std()); e=x/x.std()*(y/y.std()-r*x/x.std()); g=e.groupby(q).sum(); return r,(g**2).sum()**.5/len(x)
if __name__=='__main__':
    TR={}; TE={}
    for m in P:
        if S[m]=='C': continue
        D=P[m][:'2016-12-31'] if S[m]=='A' else P[m]['2017':]
        if len(D)<800 or D.xE.std()==0: continue
        for nm,e in ev(D).items(): (TR if S[m]=='A' else TE).setdefault(nm,[]).append(e)
    for nm in TR:
        A=pd.concat(TR[nm]); X=A.iloc[:,:-1].values; y=A.iloc[:,-1].values; mu,sd=X.mean(0),X.std(0)+1e-9; Z=(X-mu)/sd; b=np.linalg.solve(Z.T@Z+np.eye(Z.shape[1])*.02*len(Z),Z.T@(y-y.mean())); f=lambda E:pd.DataFrame(dict(p=((E.iloc[:,:-1].values-mu)/sd)@b,y=E.iloc[:,-1].values),index=E.index)
        o=[lk(f(A)),lk(f(pd.concat(TE[nm])))]; s=f'{nm:17s} link on TRAIN (fitted) {o[0][0]:+.3f} | UNSEEN 2017 on {o[1][0]:+.3f} ({o[1][1]:.3f}) n {sum(map(len,TE[nm]))}'
        for a,st in(('btc','2019'),('gold','2017')):
            E=ev(M[a][st:]).get(nm); 
            if E is not None and len(E)>20: r=lk(f(E)); s+=f' | {a} {r[0]:+.3f} ({r[1]:.3f})'
        print(s)
