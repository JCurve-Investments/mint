from ana import *; from main import paths
out=[];L=[]
RL=('f1','f1h','f1d','wait3','wait7','wait14')
for w in'ABCDEHK':
    D,B,S=load(w,.2); Gm,Fm=GF(D,D.mint); T=[.9*Gm.mean()]; P,Q=GF(D,B[...,:-1].reshape(len(B),-1)); z=frontier(P,Q,T)[0]; P0,Q0=GF(D,B[...,-1].reshape(len(B),-1)); u=frontier(P0,Q0,T)[0]
    X=[]
    for i,k,_,v0,h,(r,sg,mu,d) in paths(w,.2,600,3): X.append([mu[:12].mean()*4/v0,mu[120:360].mean()*4/v0])
    X=np.einsum('ijk,j->ik',np.array(X).reshape(-1,4,2),np.r_[.2,.8*FM]).mean(0)
    # best filter policy at equal swing, chosen on half and measured on the other
    wt=np.r_[.2,.8*FM]; Y=np.einsum('ij...,j->i...',B[...,:-1].reshape(-1,4,*B[...,:-1].shape[1:]),wt).reshape(len(Gm),-1); Z=np.einsum('ij...,j->i...',S[...,:-1].reshape(-1,4,*S[...,:-1].shape[1:]),wt).reshape(len(Gm),-1); m=D.mint.values.reshape(-1,4)@wt; ms=D.mint_s.values.reshape(-1,4)@wt; h=np.arange(len(m))//2%2; e=[]
    for a in(0,1):
        t=h==a; j=np.argmax(Y[t].mean(0)/np.sqrt(Z[t].mean(0)+1e-9)); f=lambda i:Y[i,j].mean()*(ms[i].mean()/Z[i,j].mean())**.5-m[i].mean(); I=np.flatnonzero(~t); e.append((f(I),boot(lambda q:f(I[q]),len(I))))
    r=dict(world=w,first3=X[0],d30_90=X[1],G=Gm.mean(),false=Fm.mean(),mint_net=m.mean(),days=(D.n.values.reshape(-1,4)@wt).mean())
    for nm,q in(('frontier90',z),('bound90',u)): r[nm],r[nm+'_se']=saving(q[0],q[1],Gm,Fm)
    r['filter_eq']=(e[0][0]+e[1][0])/2; r['filter_eq_se']=(e[0][1]**2+e[1][1]**2)**.5/2
    out.append(r)
    for nm in RL:
        a,b=GF(D,D[nm]); s=saving(a,b,Gm,Fm); q=eqs(D,nm,.2); top=Gm>=np.quantile(Gm,.9); fr=frontier(P,Q,[a.mean()])[0]; ss=saving(fr[0],fr[1],Gm,Fm); L.append(dict(world=w,rule=nm,kept=a.mean()/Gm.mean(),top_kept=a[top].sum()/Gm[top].sum(),false=b.mean(),saved=s[0],saved_se=s[1],frontier_same_kept=ss[0],share_of_headroom=s[0]/ss[0],equal_swing=q[0],eq_se=q[1]))
pd.set_option('display.width',250,'display.max_columns',60)
O=pd.DataFrame(out).round(3); O.to_csv('out/cycle4_worlds.csv',index=False); print(O.to_string()); L=pd.DataFrame(L).round(3); L.to_csv('out/cycle4_rules.csv',index=False); print(L.to_string())
# split: gross N
D=pd.read_pickle('/tmp/pg_info/N_0.1.pkl'); g=D.move.rank(pct=True).values>.9
for nm in('mint','f1','wait7'): x=(D[nm]+D[nm+'_c']).values; M=(D.mint+D.mint_c).values; f=lambda i:x[i][~g[i]].mean()-M[i][~g[i]].mean()*x[i][g[i]].mean()/M[i][g[i]].mean(); print('N before costs',nm,round(f(np.arange(len(x))),3),boot(f,len(x)).round(3))
