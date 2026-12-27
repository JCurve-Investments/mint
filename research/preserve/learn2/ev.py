"""Worlds with protections: python3 -B ev.py train|eval. Money = points a year of version 6's Bitcoin book at equal swing (the account feels half)."""
from two import *
lab.ready(); N0=dict(train=(19000,120,280),train2=(19000,120,280),eval=(23000,250,750),out=(23000,150,0),inn=(23000,150,0),shuffled=(26000,0,1500))
def bank(b,a,k,extra,place='all',kinds=KINDS,opt=True,shuffle=False):
    R=[]
    for w in kinds:
        for s in range(a,a+k+(extra if w=='none' else 0)):
            r1,r6,h,ci,pts,ch,X=world(b,w,s,place,shuffle=shuffle); g,wt,f,u=r6[:4]; ge=g-wt*f; on=wt>0; a0=0 if ch is None else int(ch*Y); t=np.cumsum(on&~np.r_[False,on[:-1]]); tr=np.bincount(t,g); top=np.argsort(-tr)[:max(3,round(.1*len(tr)))]; hv=h<=.75
            def rec(nm,m,F,ev):
                x=lay(r6,m); ok=lambda e:(int(e[1])==2*ci and pts[int(e[0])]>0) or (int(e[1])==2*ci+1 and pts[int(e[0])]<0); cu=(m<1)&on; cf=[e for e in ev if e[2]==3]
                R.append(dict(b=b,w=w,seed=s,rule=nm,money=eq(x,ge),on10=F[10*Y-1]>=.249,on5=F[5*Y-1]>=.249,wrong=any(not ok(e) for e in cf),right=any(ok(e) for e in cf),noticed=below(F,a0) if ch is not None and F[a0]>=.249 else np.nan,had=F[a0]>=.249 if ch is not None else np.nan,overlap=hv[cu].mean() if cu.any() else np.nan,cuts=cu.sum()/on.sum(),least=(m*h)[on].min(),kept=1+np.bincount(t,x)[top].sum()/tr[top].sum()))
            for nm,(m,F,ev) in rules(r1,r6,h,NM).items(): rec(nm,m,F[:,ci],ev)
            if opt:
                BO[0]=1; F,m=lab.bayes(b,r6); rec('best achievable',m,F[:,ci],[]); rec('perfect',np.where(X&(pts>0),.5,np.where(X&(pts<0),1.15,1.)),1.*(pts>0),[])
    return pd.DataFrame(R)
BO=[0]; NM=('today','P1','D','L1','L2') if sys.argv[1]!='train2' else ('P1','D','L1D','P1f')
def doubt():
    """best achievable doubts as much as P1: 80% no lesson"""
    for b in 'ABC':
        r=world(b,'none',1)[1]; lab.bayes(b,r); L_,P_,lp=lab.HY[b]; q=np.exp(lp); q[0]=.8; q[1:]*=.2/(q[1:].sum()*4); lab.HY[b]=(L_,P_,np.log(q))
def table(D):
    o=[]
    for (b,k),d in D.groupby(['b','rule'],sort=False):
        g=lambda w,c:d[d.w==w][c]; M=d.groupby('w').money.mean(); e=d.groupby('w').money.sem()
        o.append(dict(b=b,rule=k,ALL=M.mean(),**{w[:6]:M[w] for w in KINDS if w in M},none_err=e['none'],weak10=g('weak','on10').mean(),none10=g('none','on10').mean(),strong10=g('strong','on10').mean(),rev=lab.md(g('reversing','noticed')),mis=lab.md(g('misleading','noticed')),false=100*g('none','wrong').mean(),provedS=100*g('strong','right').mean(),overlap=d.overlap.mean(),cuts=d.cuts.mean(),least=d.least.min(),kept=d.groupby('w').kept.mean().min()))
    return pd.DataFrame(o)
def pair(D,ref='P1'):
    o=[]
    for b in 'ABC':
        P=D[D.b==b].pivot(index=['w','seed'],columns='rule',values='money')
        for k in [k for k in P if k!=ref]:
            d=(P[k]-P[ref]).groupby('w'); m,e=d.mean(),d.sem(); o.append(dict(b=b,rule=k,ALL=m.mean(),err=(e**2).sum()**.5/len(e),**{w:f'{m[w]:+.2f} ({e[w]:.2f})' for w in KINDS if w in m}))
    return pd.DataFrame(o)
if __name__=='__main__':
    st=sys.argv[1]; a,k,x=N0[st]; doubt()
    if st=='eval': Z=json.load(open(H2+'/FROZEN2.json')); assert all(hashlib.sha256(open(H2+'/'+f,'rb').read()).hexdigest()==v for f,v in Z['code'].items() if f in('soft2.py',))
    if st in('out','inn'): D=pd.concat([bank(b,a,k,x,place=st,kinds=['none','weak','strong']) for b in 'ABC'])
    elif st=='shuffled': D=pd.concat([bank(b,a,0,x,kinds=['none'],opt=False,shuffle=True) for b in 'ABC'])
    else: D=pd.concat([bank(b,a,k,x) for b in 'ABC'])
    D.to_pickle(f'/tmp/pr_learn2/{st}.pkl'); pd.set_option('display.width',250)
    if st in("out","inn"): D=D[D.rule!="L2x"]; T=D.groupby(["b","rule","w"],sort=False)[["money","on10","overlap"]].mean().unstack().reset_index(); print(T.round(2).to_string()); T.round(3).to_csv(H2+f"/out/{st}.csv",index=False)
    elif st=='shuffled': T=D.groupby(['b','rule'],sort=False).agg(harm=('money','mean'),err=('money','sem'),false=('wrong','mean'),overlap=('overlap','mean'),cuts=('cuts','mean')); print(T.round(3)); T.round(4).to_csv(H2+f'/out/{st}.csv')
    else: T=table(D) if st not in('out','inn') else D.groupby(['b','rule','w'],sort=False)[['money','on10','overlap']].mean().unstack().reset_index(); print(T.round(2).to_string()); T.round(3).to_csv(H2+f'/out/{st}.csv',index=False); Q=pair(D); print(Q.round(2).to_string()); Q.round(3).to_csv(H2+f'/out/{st}_pairs.csv',index=False)
