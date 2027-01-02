import sys; sys.path.insert(0,'/home/user/mint/research/solve/quoted'); import main; from main import *
M=MAIN|ETH; D=load(M); B,_=panel('drb','BTC'); D['drb','BTC']=front(B); K=list(D); ix=D[K[0]].index; n=len(ix); m=len(K); col=lambda c:np.column_stack([D[k][c].values for k in K]); A=np.column_stack([D[k].yb.notna().values for k in K])
q=col('yb')-col('rf'); q[~A]=np.nan; X=np.nan_to_num(col('x')); qm=np.nanmean(np.where(A.any(1)[:,None],q,0),axis=1); dq=np.full_like(q,np.nan); dq[5:]=q[5:]-q[:-5]; dq=np.where(np.isfinite(dq),dq,0.); H=20
cs=np.cumsum(X,0); Y=np.full_like(q,np.nan); Y[:-H]=(cs[H:]-cs[:-H])*252/H
F=np.stack([q,np.repeat(qm[:,None],m,1),dq],2); ok=A&np.isfinite(F).all(2)&np.isfinite(Y)
def learner(b0=np.array([1.,0,0]),tau=.5,sig=.30,wt=1/80):
    P=np.eye(3)*sig**2/tau**2; r=P@b0; S=np.full_like(q,np.nan); C=np.zeros((n,3))
    for t in range(n):
        u=t-H
        if u>=0 and ok[u].any(): f=F[u][ok[u]]; P=P+wt*f.T@f; r=r+wt*f.T@Y[u][ok[u]]
        C[t]=np.linalg.solve(P,r); S[t]=np.where(A[t],F[t]@C[t],np.nan)
    return S,C
def book(S,k=1.,slots=3,h=.0535):
    hold=[]; W=np.zeros((n,m))
    for t in range(n):
        s=S[t]; hold=[i for i in hold if np.isfinite(s[i]) and s[i]>=0]; fr=sorted([i for i in range(m) if i not in hold and np.isfinite(s[i])],key=lambda i:-s[i])
        while fr and len(hold)<slots and s[fr[0]]>h: hold.append(fr.pop(0))
        while fr and hold:
            lo=min(hold,key=lambda i:s[i])
            if s[fr[0]]-s[lo]>h: hold.remove(lo); hold.append(fr.pop(0))
            else: break
        W[t,hold]=1/slots
    L=np.vstack([np.zeros(m),W[:-1]]); R=[run(D[K[j]],pd.Series(L[:,j],ix),K[j][0],k) for j in range(m)]; return sum(r.x for r in R)['2020-03-04':],sum(r.held for r in R)['2020-03-04':],pd.Series(W.sum(0)/W.sum(),[a+b for a,b in K])
if __name__=='__main__':
    Sl,C=learner(); tw,ht,wt_=book(q); le,hl,wl=book(Sl); tw2,_,_=book(q,2.); le2,_,_=book(Sl,2.); ch,_,_=book(np.where(A,Y,np.nan))
    show('twin (quote) less bills',tw); show('learner less bills',le); a,e=show('MAIN learner less twin',le-tw); print('  t %.2f'%(a/e),'lowest wealth against twin %.3f'%((1+le).cumprod()/(1+tw).cumprod()).min()); show('double cost',le2-tw2); show('to 2021',(le-tw)[:'2021']); show('since 2022',(le-tw)['2022':]); show('twin less bills since 2022',tw['2022':]); show('twin double cost less bills',tw2)
    ru,_=pool(D,MAIN,part('rule')); ru=ru.reindex(tw.index).fillna(0); show('twin less equal-weight 10% rule',tw-ru); show('learner less equal-weight 10% rule',le-ru); show('cheat less bills (next 20 sessions known)',ch)
    print('share in: twin %.2f learner %.2f'%(ht.mean(),hl.mean())); print('coefficients at year ends',{int(y):C[np.where(ix.year==y)[0][-1]].round(2).tolist() for y in range(2020,2026)}); print('twin where',wt_.round(2).to_dict())
