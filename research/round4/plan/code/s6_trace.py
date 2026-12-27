"""One cause at a time from my reading to the published program's (opened after commit of the blind numbers)."""
from sim import *; import sim
X=load(); N=len(X['m']); i20=X['i20']; nl=['MINT original','MINT refined','CORE refined','GROWTH refined','Full trend + crash','60% refined MINT+200']; C={k:CAND[k] for k in nl}
def circ(rng,B,n,X,L=91,share20=.5):          # blocks wrap round the end
    nb=-(-n//L); late=rng.random((B,nb))<share20; a=np.where(late,rng.integers(0,N-i20,(B,nb)),rng.integers(0,N,(B,nb)))[...,None]+np.arange(L); return np.where(late[...,None],i20+a%(N-i20),a%N).reshape(B,-1)[:,:n]
state={}
def whole(rng,B,n,X,L=91,share20=.5):         # one record shape for a whole history, wrapped
    late=rng.random(B)<share20; state['late']=late; nb=-(-n//L); a=rng.integers(0,10**9,(B,nb))[...,None]+np.arange(L); a=a.reshape(B,-1)[:,:n]; return np.where(late[:,None],i20+a%(N-i20),a%N)
def show(t,R): 
    for k in nl: s=summary(R[k]); O.append(dict(step=t,candidate=k,**{a:round(float(b),2) for a,b in s.items()},lo10=round(float(np.quantile(R[k][3650][:,0],.05)),2),hi10=round(float(np.quantile(R[k][3650][:,0],.95)),2)))
O=[]; show('0 my reading',many(X,C)); show('1 blocks wrap round',many(X,C,drawer=circ)); show('2 one shape per history',many(X,C,drawer=whole))
# 3: belief set for each shape apart: price per shape; 4: the 200-day version also gets 14 at full size instead of the same price of risk
def two(own,B=6000,chunk=500,seed=1):
    rng=np.random.default_rng(seed); out={k:{d:[] for d in(2008,3650)} for k in nl}; w15=np.full(N,1/N); w20=np.r_[np.zeros(i20),np.full(N-i20,1/(N-i20))]
    for i in range(0,B,chunk):
        b=beliefs(rng,chunk); ix=whole(rng,chunk,3650,X); l8=state['late']; P={k:np.where(l8,price(X,b['m'],w20,k if own else 'm','r'+(k if own else 'm')),price(X,b['m'],w15,k if own else 'm','r'+(k if own else 'm'))) for k in 'mlf'}
        for k in nl:
            x=sim.account(X,ix,P[C[k][0]],b,C[k]); e=np.cumsum(np.log1p(x),1); u=np.maximum(np.maximum.accumulate(e,1),0); f=np.maximum.accumulate(u-e,1)
            for d in(2008,3650): out[k][d].append(np.c_[100*np.expm1(e[:,d-1]*365/d),100*-np.expm1(-f[:,d-1])])
    return {k:{d:np.concatenate(v) for d,v in o.items()} for k,o in out.items()}
show('3 level set per shape',two(False)); show('4 the 200-day form and CORE also 14 at full size',two(True))
O=pd.DataFrame(O); O.to_csv(OUT+'trace.csv',index=False); print(O.pivot(index='candidate',columns='step',values='ret').to_string()); print(O.pivot(index='candidate',columns='step',values='ret10').to_string()); print(O.pivot(index='candidate',columns='step',values='f5').to_string()); print(O.pivot(index='candidate',columns='step',values='f10').to_string()); print(O[O.step.str[0]=='4'].to_string())
