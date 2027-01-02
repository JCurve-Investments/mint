"""the one exam. python3 exam.py dry  = the same program on development markets posing as fresh (debugging); python3 exam.py open"""
from learner2 import *; from floor import capped; from d2a import clones,C,I0; from d2c import learn2,gain
from d5a import targets; import parts,warnings; warnings.filterwarnings('ignore')
DRY=sys.argv[1]!='open'; KN=('us','abroad','other','pre','coin2'); WT=dict(us=1.,abroad=1.,other=1.,pre=.5,coin2=.1)
DEV={m:M for m,M in dev().items()}; r_=pickle.load(open(W+'d2a.pkl','rb')); DZ={m:(k,A) for m,k,p,A in r_}
if DRY:
    nm=list(DEV); F={}
    for i,m in enumerate(nm[::3]): k=DEV[m]['kind']; F[m]=dict(DEV[m],kind='coin2' if k=='coin' else 'other' if k!='share' else ('us','abroad','pre')[i%3])
    for m in F: DEV.pop(m)
else: F=pickle.load(open(W+'fresh.pkl','rb'))
POOL=dict(us=('share',),abroad=(),other=('fund','futfx'),pre=(),coin2=('coin',)); S={}; QL=[]; LO=[]; EX=[]
def add(t,f,k,y,c): S.setdefault(t,{}).setdefault(f,[]).append((k,y,c))
for kd in KN:
    Ms=[prep(M) for M in F.values() if M['kind']==kd]; Ds=[prep(M) for m,M in DEV.items() if M['kind'] in POOL[kd]]; n=len(Ms); ppy=Ms[0]['ppy']
    cal,X,Y,DN=stack2(Ms+Ds,5,0 if kd in('us','coin2') else 1); X=X.astype(float); Y=Y.astype(float); Ws,FF=learn(X,Y,DN,TW2,.5**(1/(5*ppy)),60.,10.,5,np.ones(len(N2)))
    wm=Ws[int(len(Ws)*.1):].mean(0); HS=np.einsum('tjk,k->tj',X,wm).clip(-4,5); del X,Y
    ZF={f:[] for f in 'BG'}; yy=[years(M) for M in Ms]
    for j,M in enumerate(Ms):
        y=yy[j]; v=swing(M,cal,FF,j); vs=swing(M,cal,HS,j); v20=swing(M,cal,np.zeros_like(FF),j); q=(ql(M,v),ql(M,vs)); QL.append((kd,)+q); H0={}
        for f in 'BG':
            H0[f]=hold(M,f,size(M,M['v'])); H=hold(M,f,size(M,v)); Hs=hold(M,f,size(M,vs)); add('1 swing learner',f,kd,y,compare(M,H,H0[f])); add('1 a day late',f,kd,y,compare(M,H,H0[f],True)); add('1 less its own average held still',f,kd,y,compare(M,H,Hs))
            Hc,lo=capped(H0[f],H,M['ex'],M['cost']); LO.append((kd,lo)); add('1 with the floor',f,kd,y,compare(M,Hc,H0[f]))
            fu=pd.Series(np.r_[M['r'][1:]**2,np.nan])[::-1].rolling(20,min_periods=1).mean()[::-1].fillna(1e9).values**.5; add('perfect sight of the next 20 days',f,kd,y,compare(M,hold(M,f,size(M,fu)),H0[f]))
            ZF[f].append(clones(M,f))
        a,T,n0=targets(M,3)
        if len(M['p'])>n0+M['ppy']*1.5:
            m2=dict(M); m2['s0']=n0; m2['u']=np.nan_to_num(M['u']*M['tg']/a); m2['cs']=np.nan_to_num(M['cs']*M['tg']/a); vy=np.fmax(M['v']*M['ppy']**.5,1e-4); w=lambda t:np.minimum(t/vy,1.); y2=years(m2)
            for f in 'BG': h0=hold(M,f,w(a)); add('3 normal swing, only down',f,kd,y2,compare(m2,hold(M,f,w(np.fmin(T['expanding'],a))),h0)); add('3 both ways',f,kd,y2,compare(m2,hold(M,f,w(T['expanding'])),h0))
        q=(M['ix']>=pd.Timestamp('1985-01-01')) if kd!='pre' or DRY else (M['ix']>=pd.Timestamp('1962-01-01')); ix=M['ix'][q]; back=0
        if kd=='pre' and not DRY: ix=ix+pd.Timedelta(days=8766); back=48                  # the doors program starts in 1985: 1962-84 is moved 24 years on and put back
        r=parts.one((kd,(kd,M['ppy'],ix,M['p'][q],M['ex'][q],M['cost']),0.))[3].get('P2 size by swing') if len(ix)>1000 else None
        if r is not None:
            yr=np.zeros(NH); n_=half(ix)[int(M['ppy'])+20:len(ix)-1]-back; yr[:]=np.bincount(n_,minlength=NH)/M['ppy']; z=lambda x:np.r_[np.zeros(130-back),x,np.zeros(back)]; add('4 size by swing against random sizes','B',kd,yr,dict(g=z(r['a']-r['r']),n=z(r['n1']),d=z(r['n2']),fall=(1,1))); EX.append((kd,r['RR'],yr.sum()))
    for f in 'BG':
        for M,A in zip(Ms,ZF[f]): pass
        ZD=[DZ[m][1][f] for m,M in DEV.items() if M['kind'] in POOL[kd]]; Z=np.array(ZF[f]+ZD).astype(float); ok=(Z[:,0,5].sum(1)/ppy>=1)&(Z[:,I0,1].sum(1)>0); k_=np.flatnonzero(ok); Zk=Z[ok]; pp=np.full(len(Zk),ppy); own=k_<n
        for mo in('free','money'):
            ch=learn2(Zk,pp,mo); Dg,Yg=gain(Zk[own],pp[own],ch)
            for a_,b_ in zip(Dg,Yg): add('2 clones, grade without profit' if mo=='free' else '2 clones, grade by profit',f,kd,b_,dict(g=a_,n=a_,d=a_,fall=(1,1)))
    print(kd,n,'markets done; weights',{a:round(float(b),2) for a,b in zip(N2,Ws[-1]) if abs(b)>.1},flush=True)
pickle.dump((S,QL,LO),open(W+('dry' if DRY else 'exam')+'.pkl','wb'))
def both(t,key,hs=slice(None),wt=WT,kinds=KN):
    """mean of forms B and G, error from half-years common to forms and markets"""
    L=[]; g=[pool(S[t][f],key,kinds,wt,hs) for f in S[t]]; m=np.mean([x[0] for x in g]); # joint error
    inf=0
    for f in S[t]:
        W_=0; z=np.zeros(NH)
        for k in kinds:
            Q=[(r[2][key][hs],r[1][hs]) for r in S[t][f] if r[0]==k and r[2] is not None]
            if not Q: continue
            D=np.sum([a for a,_ in Q],0); Y=np.sum([b for _,b in Q],0)
            if Y.sum()<=0: continue
            w=1. if wt is None else wt[k]; e=np.zeros(NH); e[hs]=(D-D.sum()/Y.sum()*Y)/Y.sum(); z+=w*e; W_+=w
        inf=inf+z/W_/len(S[t])
    c=(inf!=0).sum(); return m,(inf**2).sum()**.5*(c/max(c-1,1))**.5
from scipy.stats import norm
MAIN={'1 swing learner':'n','2 clones, grade without profit':'n','3 normal swing, only down':'n','4 size by swing against random sizes':'g'}; pv={}
rr={k:np.sum([a*w for kk,a,w in EX if kk==k],0)/max(sum(w for kk,a,w in EX if kk==k),1e-9) for k in KN if any(kk==k and w>0 for kk,a,w in EX)}; sdr=float(np.std(sum(WT[k]*v for k,v in rr.items())/sum(WT[k] for k in rr)))
for t in S:
    o=f'{t:38s}'
    for key in 'gnd': m,e=both(t,key); o+=f' {key} {m:+.3f} ({e:.3f})'
    m,e=both(t,'n',wt=None); o+=f' | kinds equal {m:+.3f} ({e:.3f})'
    for k in KN:
        try: m,e=both(t,MAIN.get(t,'n'),kinds=(k,)); o+=f' | {k} {m:+.3f} ({e:.3f})'
        except Exception: pass
    a=both(t,MAIN.get(t,'n'),slice(0,186)); b=both(t,MAIN.get(t,'n'),slice(186,212)); o+=f' | to 2012 {a[0]:+.3f} ({a[1]:.3f}) after {b[0]:+.3f} ({b[1]:.3f})'
    fl=[np.mean([x[2]['fall'][0]/x[2]['fall'][1] for f in S[t] for x in S[t][f] if x[0]==k and x[2] and x[2]['fall'][1]>0]) for k in KN if any(x[0]==k for f in S[t] for x in S[t][f])]; print(o+' | yearly fall '+' '.join(f'{x:.3f}' for x in fl))
    for f in S[t]: print(' '*8,f,' '.join(f"{k} {v[0]:+.3f}({v[1]:.3f})" for k,v in pool(S[t][f],MAIN.get(t,'n'),KN,WT)[2].items()))
    if t in MAIN: m,e=both(t,MAIN[t]); e=max(e,sdr) if t[0]=='4' else e; pv[t]=2*norm.sf(abs(m/e))
print('spread of random draws for test 4:',{k:round(float(np.std(v)),3) for k,v in rr.items()},'weighted',round(float(np.std(sum(WT[k]*v for k,v in rr.items())/sum(WT[k] for k in rr))),3))
h=0
for i,(t,p) in enumerate(sorted(pv.items(),key=lambda z:z[1])): h=max(h,min(1,p*(len(pv)-i))); print(f'{t:38s} p {p:.4f} Holm {h:.4f}')
for k in KN: q=np.array([x[1:] for x in QL if x[0]==k]); print(k,'forecast gain (QLIKE) learner %.3f, held still at its average %.3f, markets better %.2f'%(np.nanmean(q[:,0]),np.nanmean(q[:,1]),np.nanmean(q[:,0]>0)),'| lowest learner/twin wealth with floor',round(min(x[1] for x in LO if x[0]==k),3))
