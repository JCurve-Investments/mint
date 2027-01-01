"""repair: BAYES as a divider of money BETWEEN markets, plain-holding part taken out. python3 b2.py dev|sealed"""
from run import *; PH=sys.argv[1]
P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); A_={m:P[m] for m in P if S[m]=='A'}
def clean(D):
    """E1's excess less what plain holding explains (yearly-old slope, past only)"""
    h=D.hold.values*D.u.values; x=D.xE.values; f=lambda z:pd.Series(z).ewm(halflife=500,min_periods=120).mean().shift(1); b=(f(h*x)/f(h*h)).fillna(.5).values; E=D.copy(); E['xE']=x-b*h; return E
def beliefs(X,TR,kind,end_fit):
    g={'own':lambda D:D,'beyond holding':clean,'holding':lambda D:D.assign(xE=D.hold*D.u,h0=D.hold)}[kind]; ZT=pd.DataFrame({m:monthly(g(D)) for m,D in TR.items()}).sort_index(); B=Bayes().fit(ZT[:pd.Period(end_fit,'M')],None); c=ZT.mean(axis=1).where(ZT.notna().sum(axis=1)>=5); O={}
    for m,D in X.items():
        z=monthly(g(D)).reindex(c.index)-c; m_=np.zeros(len(c)+1)
        for (a,h),k in B.h: m_+=k*kal(z.where(c.notna()).values,a,phi(h),B.rv,0.)[0]
        O[m]=pd.Series(m_[:-1],c.index)
    return pd.DataFrame(O),B
def sizes(X,Q,K,kap):
    """1 + kap x own belief, 0 to 3, mean 1 within the kind each month: no market timing"""
    W=(1+kap*Q).clip(0,3); liv=pd.DataFrame({m:pd.Series(1.,D.index.to_period('M').unique()) for m,D in X.items()}).reindex(Q.index); W=W*liv; 
    for k in set(K[m] for m in X): c=[m for m in X if K[m]==k]; W[c]=W[c].div(W[c].mean(axis=1),axis=0)
    return {m:D.E1.values*W[m].reindex(D.index.to_period('M')).ffill().fillna(1.).values for m,D in X.items()}
se=lambda s:f'{s.mean():+.2f} ({s.std()/len(s)**.5:.2f})'
def show(X,a,b,end_fit,kinds,kaps,lab):
    for kd in kinds:
        Q,B=beliefs(X,A_,kd,end_fit)
        for kp in kaps:
            H=sizes(X,Q,K,kp); s,l,_=book(X,K,H,a,b); by={k:se(book(X,K,H,a,b,only=k)[0]) for k in('share','fund','fut')}; X2={m:D.assign(c=2*D.c,xE=D.xE-D.c*D.E1.diff().abs().fillna(0)) for m,D in X.items()}; s2=book(X2,K,H,a,b)[0]
            print(f'{lab} {kd:15s} k {kp}: one book gain {se(s)} half-years up {(s>0).sum()}/{len(s)} double cost {se(s2)} by kind {by} lowest {l:.3f} own spread of belief {Q.iloc[-60:].std().std():.2f} hyper {max(B.h,key=lambda z:z[1])[0]}',flush=True)
def mint(kd,kp,end_fit):
    Q,B=beliefs({'btc':M['btc'],'gold':M['gold']},A_,kd,end_fit); W=(1+kp*Q).clip(0,3); D=pd.DataFrame({a:M[a].xE*M[a].k for a in M})['2015-10-01':].fillna(0); w=W.reindex(D.index.to_period('M')); w.index=D.index; w=w.div(w.mean(axis=1),axis=0).fillna(1); e=.5*D.sum(axis=1); x=.5*(D*w[D.columns]).sum(axis=1)-.0005*w.diff().abs().sum(axis=1)*.3
    for st in('2015-10-01','2019'): X,E=x[st:],e[st:]; y=X*E.std()/X.std()-E; q=y.index.year*2+(y.index.month>6); print(f'   MINT, money moved between the halves since {st}: {se(200*y.groupby(q).sum())} mean share Bitcoin {w.btc[st:].mean()/2:.2f}')
if __name__=='__main__':
    if PH=='dev':
        show(A_,T('2001'),T('2011'),'2000-12',('own','beyond holding','holding'),(2.,),'TRAIN 2001-10'); show(A_,T('2011'),T('2017'),'2010-12',('own','beyond holding','holding'),(1.,2.,4.),'TRAIN 2011-16'); show(A_,T('2017'),T('2025-07-01'),'2016-12',('own','beyond holding','holding'),(2.,),'TRAIN 2017 on')
    else:
        X={m:P[m] for m in P if S[m]=='C'}; show(X,T('2017'),T('2025-07-01'),'2016-12',('beyond holding','own','holding'),(2.,),'SEALED 2017 on'); mint('beyond holding',2.,'2016-12')
