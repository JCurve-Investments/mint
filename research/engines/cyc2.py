import sys; from spec import *; import real,runw,matrix
from sklearn.ensemble import HistGradientBoostingRegressor as GB
a='gold'; NN=runw.SP(a); S=['cash','E1','hold','slow','short','dips']; I=[NN.index(s) for s in S]; K=6; iE=1; yr=252.; H=14; STEP=5; g0=np.random.default_rng(3)
y=real.panel(); P={}
for m,g in y.groupby('m'):
    c=g.sort_values('date').set_index('date').c.dropna(); c=c[c>0]; r=c.pct_change().abs(); c=c[(r<.5)|r.isna()]
    if len(c)<1500 or m in('CL=F','ZT=F'): continue
    W=real.daily(c); R,w,V=allspecs(W); X=runw.feats(W,w,R); P[m]=(np.array([R[n] for n in S],np.float32).T,X,W['days'],np.array([w[n] if n in w else np.zeros(len(X)) for n in S],np.float32).T,V)
ms=sorted(P); tr=[m for i,m in enumerate(ms) if i%2==0 and m!='GC=F']; te=[m for m in ms if m not in tr]; cut=np.datetime64('2013-01-01'); print(len(tr),'to learn,',len(te),'to test')
def tg(Y,d): L=np.log1p(np.clip(Y,-.95,None)); C=np.r_[np.zeros((1,Y.shape[1])),np.cumsum(L,0)]; return (C[d+H]-C[d])*yr/H
def fit(X,G): return [None if i==iE else GB(max_iter=120,learning_rate=.05,max_leaf_nodes=16,min_samples_leaf=500,l2_regularization=50.).fit(X,np.clip(G[:,i]-G[:,iE],-8,8)) for i in range(K)]
XR=[];GR=[]
for m in tr:
    Y,F,d,_,_=P[m]; j=np.arange(260,len(Y)-H,11); j=j[d.values[j+H]<cut]
    if len(j): XR.append(F[j]); GR.append(tg(Y,j))
XR=np.concatenate(XR);GR=np.concatenate(GR); D=matrix.load(a,1,('Y','X')); T=D['Y'].shape[1]; dd=np.arange(5,T-H,11); XS=D['X'][:,dd].reshape(-1,D['X'].shape[2]); L=np.log1p(np.clip(D['Y'][:,:,I],-.95,None)); C=np.concatenate([np.zeros((len(L),1,K)),np.cumsum(L,1)],1); GS=((C[:,dd+H]-C[:,dd])*yr/H).reshape(-1,K); n=130000; ix=g0.choice(len(XS),n,replace=False); jx=g0.choice(len(XR),min(n,len(XR)),replace=False)
M={'a made-up':fit(XS[ix],GS[ix]),'b real':fit(XR[jx],GR[jx]),'c both':fit(np.r_[XS[ix],XR[jx]],np.r_[GS[ix],GR[jx]])}
def sticky(p,T,edge=.05):
    o=np.zeros((T,K),np.float32); c=iE
    for i in range(T):
        if i%STEP==0:
            q=p[min(i//STEP,len(p)-1)]; b=int(q.argmax())
            if q[b]-q[c]>edge: c=b
        o[i,c]=1
    return o
def follow(Y,s,t=.1):
    L=np.log1p(np.clip(Y,-.95,None)); C=np.r_[np.zeros((1,K)),np.cumsum(L,0)]; T=len(Y)-s; o=np.zeros((T,K),np.float32)
    for i in range(0,T,21): q=C[s+i]-C[max(0,s+i-252)]; z=np.exp((q-q.max())/t*2); o[i:i+21]=z/z.sum()
    return o
def sc(Y,W,V,al):
    w=(al*W).sum(1); c=Y[:,0]; r=(al*Y).sum(1); mv=np.abs(np.diff(al,axis=0,prepend=al[:1])); r=r-(np.abs((mv*W).sum(1)) if False else np.abs((np.diff(al,axis=0,prepend=al[:1])*W).sum(1)))*.0005; e=Y[:,iE]-c; x=r-c; k=x.std()/max(e.std(),1e-9); q=x-k*e; return 252*q.mean()/max(x.std()*252**.5,1e-9)*10
O=[]
for m in te:
    Y,F,d,W,V=P[m]; s=max(260,np.searchsorted(d.values,cut))
    if len(Y)-s<500: continue
    for nm,mm in M.items():
        p=np.array([np.zeros(len(F[s::STEP])) if q is None else q.predict(F[s::STEP]) for q in mm]).T; z=tg(Y,np.arange(s,len(Y),STEP)[:-H]); lk=np.corrcoef((p[:-H]-p[:-H].mean(1,keepdims=True)).ravel(),(z-z.mean(1,keepdims=True)).ravel())[0,1]
        for e in(0,.05,.15): O.append((nm,f'move if gain>{e}',m,sc(Y[s:],W[s:],V[s:],sticky(p,len(Y)-s,e)),lk))
    O.append(('follow last year','',m,sc(Y[s:],W[s:],V[s:],follow(Y,s)),np.nan))
    for i,n_ in enumerate(S):
        if n_ not in('cash','E1'): al=np.zeros((len(Y)-s,K)); al[:,i]=1; O.append(('only '+n_,'',m,sc(Y[s:],W[s:],V[s:],al),np.nan))
    al=np.zeros((len(Y)-s,K)); al[:,[1,2]]=.5; O.append(('half E1 half hold','',m,sc(Y[s:],W[s:],V[s:],al),np.nan))
O=pd.DataFrame(O,columns=['form','rule','market','gain10','link']); O['kind']=np.where(O.market.str.contains('=F|=X'),'futures and currencies','shares, funds, indices'); O.to_csv('out_cyc2.csv',index=False)
G=O.groupby(['kind','form','rule']); print(pd.DataFrame(dict(gain_per_10_swing=G.gain10.mean(),err=G.gain10.sem(),plus=G.gain10.apply(lambda x:(x>0).mean()),link=G.link.mean(),n=G.size())).round(3).to_string()); print(O[O.market=='GC=F'].round(2).to_string())
