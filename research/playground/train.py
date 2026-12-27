"""python3 -B train.py <job> <bank> <sev> <histories> <part> <parts>  -> /tmp/w/pg_<job>_<bank>_<sev>_<part>.pkl ; read with table.py. Per history: gain at equal swing against version 6, falls, share of great winners' profit."""
from pg import *
import pickle,time
JOBS={'one':{'6':{}}|C_|{'RH':dict(RH=1),'small':dict(k=.7)}}
TWO={'C1P':dict(C1=-1.),'C1S':dict(C1=-2.),'N':dict(crash=0.),'CR':dict(C1=5.,C2=5.),'CRR':dict(C1=5.,C2=5.,R1=365.),'F1R':dict(F1=1.,C1=5.,R1=365.)}
JOBS['two']={'6':{},'C1':C_['C1'],'C2':C_['C2'],'R1':C_['R1']}|TWO
JOBS['dev']={'6':{}}|{k:C_[k] for k in('F1','R1','S1','C1','C2')}|{k:TWO[k] for k in('C1S','CR','CRR','F1R')}
JOBS['three']={'6':{}}|{k:C_[k] for k in('F1','F1L','F1L2')}|{'small':dict(k=.7)}
JOBS['safe']={'6':{},'no brake':dict(brake=9.),'no 200':dict(ma=False),'neither':dict(ma=False,brake=9.),'R1':C_['R1'],'R2':C_['R2']}
SH=dict(F1=1.,C2=5.); JOBS['four']={'6':{}}|{v+s:(v,o) for v in '2346' for s,o in {'':{},' C2':dict(C2=5.),' shield':SH}.items() if (v+s)!='6' and not (v=='2' and s==' C2')}|{'6 btc':dict(nog=True),'6 btc shield':dict(nog=True)|SH,'6 gold':dict(nob=True),'2 btc':('2',dict(nog=True)),'2 gold':('2',dict(nob=True))}
JOBS['ladder']={'6':{}}|{f'size {k}':dict(k=k/100) for k in(85,70,55,40,25)}|{'F1':C_['F1'],'F1 at 70':dict(F1=1.,k=.7),'C1':C_['C1'],'shield':SH}
JOBS['refill']={'6':{}}|{v:(v,{}) for v in '24'}|{v+' refill':(v,dict(refill=1)) for v in '246'}
def own(n): return n.split(' ')[0] if n[0] in '2346' and n[1:4]!=' bt' and n[1:4]!=' go' else ' '.join(n.split(' ')[:2])
def winners(w,p):
    """episodes of the baseline: contiguous days with a holding; (start,end,profit in points of the account)"""
    r=np.r_[p[1:]/p[:-1]-1]; g=50*w*r; on=w>0; d=np.diff(np.r_[0,on.astype(int),0]); return [(a,b,g[a:b].sum()) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if b>S0]
def study(mk,names,n,ver='6'):
    R=np.empty((n,len(names),N3)); F=np.empty((n,N3)); W=[]; X=[]
    for h in range(n):
        M,x=mk(h); c={}; p=M.p[::24]; ep=None
        for j,(k,s) in enumerate(names.items()):
            v,s=(s if isinstance(s,tuple) else (ver,s)); r,w,e=one2(M,x,v,s,c); R[h,j]=r[S0:]; g=50*w*(p[1:]/p[:-1]-1)
            if j==0: ep=winners(w,p)
            W+=[(h,k,q,e0[2],g[max(e0[0]-2,0):e0[1]].sum()) for q,e0 in enumerate(ep)]; X.append((h,k,e['turn'],e['cost'],100*w[S0:].mean()/2))
        F[h]=M.ir[S0:]
    return R,F,pd.DataFrame(W,columns='h name ep base own'.split()),pd.DataFrame(X,columns='h name turn cost use'.split())
def summary(R,F,W,X,names,ref=0,own=None):
    """rows per name: levels and equal-swing differences per history"""
    sw=lambda y:(y-F).std(); q=R[:,ref]; ab=cagr(q); fb=fall(q); e=W[W.name==list(names)[0]]; top=e[e.base>=e.base.quantile(.9)][['h','ep']]; T_=W.merge(top,on=['h','ep']).groupby('name')[['base','own']].sum(); lose=W[W.base<0].groupby('name').own.sum(); lb=lose.iloc[0] if len(lose) else 1; out=[]
    for j,k in enumerate(names):
        if own: q=R[:,list(names).index(own(k))]; ab=cagr(q); fb=fall(q)
        r=R[:,j]; s=sw(q)/max(sw(r),1e-9); y=scaled(r,F,s); a=cagr(r); xx=X[X.name==k]
        out.append(dict(name=k,ret=a,fall=fall(r),eq=cagr(y)-ab,dn=cagr(r)-cagr(scaled(q,F,1/s)) if s>1 else cagr(y)-ab,eqfall=fall(y)-fb,scale=s,kept=100*T_.own[k]/T_.base[k],losers=lose.get(k,np.nan)/len(R)/3,cost=xx.cost.mean(),use=xx.use.mean()))
    return out
if __name__=='__main__':
    job,bank,sev,n,p,k=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); O=[]; J=JOBS[job]
    if bank==1:
        sys.path.insert(0,'/home/user/exam'); import exam; L=list(exam.WORLDS); fam=lambda w:exam.WORLDS[w]['family']; mk=lambda w:(lambda h:exam.make(w,h+int(sev)))
    else: L=WORLDS; fam=lambda w:FAM[w]; mk=lambda w:(lambda h:make(w,h,bank,sev))
    for w in L[p::k]:
        for q in summary(*study(mk(w),J,n),J,own=own if job in('four','refill') else None): O.append(dict(family=fam(w),world=w)|q)
    pickle.dump(O,open(f'/tmp/w/pg_{job}_{bank}_{sev:g}_{p}.pkl','wb'))
