import numpy as np,pandas as pd,sys,time,zlib
X='/tmp/chain/x/';AGE=365;U=np.uint64;NUL=pd.util.hash_array(np.array([''],dtype=object))[0]
D=pd.date_range('2009-01-03','2025-06-30');t0=time.time()
def find(S,q):  # S sorted; index or -1
    if len(S)==0 or len(q)==0: return np.full(len(q),-1)
    i=np.searchsorted(S,q);i[i==len(S)]=0;return np.where(S[i]==q,i,-1)
# live store: main sorted + one sorted buffer
MK=np.zeros(0,U);MD=np.zeros(0,'i2');MA=np.zeros(0,bool);BK=[];BD=[]
bufk=np.zeros(0,U);bufd=np.zeros(0,'i2')
hub={} # recent busy
from collections import deque
win=deque()
def hubs():
    a=np.sort(np.concatenate([w for w in win])) if win else np.zeros(0,U)
    if len(a)==0: return a
    s=np.flatnonzero(np.r_[True,a[1:]!=a[:-1]]);c=np.diff(np.r_[s,len(a)]);return a[s][c>=3]
def uniq(a):
    a=np.sort(a);return a[np.r_[True,a[1:]!=a[:-1]]] if len(a) else a
N=len(D);B=3
tot=np.zeros((N,B));dl=np.zeros((N,15,B));selfv=np.zeros((N,B));house=np.zeros((N,B));late=np.zeros((N,B));viaHub=np.zeros(N);viaPool=np.zeros(N);dust=np.zeros((N,B));nfound=np.zeros(N);ninp=np.zeros(N);big=[]
# tracked outputs: key, origin day, hop, amounts
TK=np.zeros(0,U);TO=np.zeros(0,'i4');TH=np.zeros(0,'i1');TV=np.zeros((0,B));TF=np.zeros(0,bool)
mix=U(0x9E3779B97F4A7C15)
for n,day in enumerate(D):
    z=np.load(X+str(day.date())+'.npz')
    if 'ok' not in z.files: win.append(np.zeros(0,U)); continue
    H=hubs()
    ok,ov,oa,ot=z['ok'],z['ov'].astype('f8'),z['oa'],z['ot'];ik,iv,ia,it=z['ik'],z['iv'].astype('f8'),z['ia'],z['it'];tk,tni=z['tk'],z['tni']
    # ages
    m=find(MK,ik);age=np.full(len(ik),-1)
    f=m>=0;age[f]=n-MD[m[f]];MA[m[f]]=False
    b=find(bufk,ik);f2=b>=0;age[f2]=n-bufd[b[f2]]
    old=age>=AGE;nfound[n]=(f|f2).sum();ninp[n]=len(ik)
    keep=np.ones(len(bufk),bool);keep[b[f2]]=False
    s=np.argsort(ik);IKs=ik[s]
    spent=find(IKs,ok)>=0
    nk=np.concatenate([bufk[keep],ok[~spent]]);nd=np.concatenate([bufd[keep],np.full((~spent).sum(),n,'i2')]);o=np.argsort(nk,kind='stable');bufk,bufd=nk[o],nd[o]
    if len(bufk)>600000 or n%60==59:
        k=MA;a=np.concatenate([MK[k],bufk]);dd=np.concatenate([MD[k],bufd]);o=np.argsort(a,kind='stable');MK,MD=a[o],dd[o];MA=np.ones(len(MK),bool);bufk=np.zeros(0,U);bufd=np.zeros(0,'i2')
    # transaction tables
    ts=np.argsort(tk);TKs=tk[ts];nt=len(tk);iI=find(TKs,it);oI=find(TKs,ot)
    inv=np.bincount(iI,iv,nt);ni=tni[ts]
    oord=np.argsort(oI,kind='stable');
    iaH=find(H,ia)>=0;oaH=(find(H,oa)>=0)&(oa!=NUL)
    pair=np.sort(it*mix^ia);osel=(find(pair,ot*mix^oa)>=0)&(oa!=NUL)
    osum=np.bincount(oI,ov,nt)
    def prop(ti,Or,Hp,V,F,first):
        """ti = transaction index of each tracked input"""
        global TK,TO,TH,TV,TF
        # group by (tx, origin, hop, houseflag)
        g=(ti.astype('i8')*20000+Or)*16+Hp*2+F;so=np.argsort(g,kind='stable');g=g[so];st=np.flatnonzero(np.r_[True,g[1:]!=g[:-1]])
        t=ti[so][st];Or=Or[so][st];Hp=Hp[so][st];F=F[so][st];V=np.add.reduceat(V[so],st,axis=0)
        if not first:
            tt=np.bincount(t,V.sum(1),nt);p=(ni[t]>=5)&(tt[t]<.5*inv[t])
            arrive(Or[p],V[p],F[p],1);t,Or,Hp,V,F=t[~p],Or[~p],Hp[~p],V[~p],F[~p]
        else: pass
        # expand on outputs
        lo=np.searchsorted(oIs,t);hi=np.searchsorted(oIs,t,side='right');c=hi-lo
        e=c==0
        if e.any(): np.add.at(dust,Or[e],V[e])
        r=np.repeat(np.arange(len(t)),c);off=np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c)+np.repeat(lo,c);oi=oord[off]
        sh=ov[oi]/osum[t[r]];W=V[r]*sh[:,None];Or=Or[r];Hp=Hp[r]+1;F=F[r]
        se=osel[oi]
        if first: np.add.at(selfv,Or[se],W[se])
        else:
            # back to an address already holding it: keep following
            se=np.zeros(len(oi),bool)
        h=oaH[oi]&~se;arrive(Or[h],W[h],F[h],0)
        q=~se&~h
        return ok[oi[q]],Or[q],Hp[q],W[q],F[q]
    def arrive(Or,V,F,how):
        g=~F;Or=Or[g];V=V[g];l=n-Or;k=l<=14;np.add.at(dl,(Or[k],l[k]),V[k])
        if how: viaPool[n]+=V.sum()
        else: viaHub[n]+=V.sum()
    oIs=oI[oord]
    a=np.flatnonzero(old);V=np.zeros((len(a),B));bd=np.where(age[a]<1095,0,np.where(age[a]<1825,1,2));V[np.arange(len(a)),bd]=iv[a];tot[n]=V.sum(0)
    # coins already followed never are 'old' here (tracked < 15 days)
    hf=iaH[a]&(ia[a]!=NUL);house[n]=V[hf].sum(0)
    new=[]
    if len(a): new.append(prop(iI[a],np.full(len(a),n,'i4'),np.zeros(len(a),'i8'),V,hf,True))
    # earlier tracked outputs spent today
    k=n-TO<=14;TK,TO,TH,TV,TF=TK[k],TO[k],TH[k],TV[k],TF[k]
    cur=(TK,TO,TH.astype('i8'),TV,TF)
    hop=0;store=[]
    pend=[cur]+new
    while pend and hop<7:
        nxt=[]
        for c in pend:
            K,Or,Hp,V,F=c
            if len(K)==0: continue
            i=find(IKs,K);y=(i>=0);store.append((K[~y],Or[~y],Hp[~y],V[~y],F[~y]))
            y&=(Hp<6)&(V.sum(1)>.01)
            if y.any(): nxt.append(prop(iI[s[i[y]]],Or[y],Hp[y],V[y],F[y],False))
        pend=nxt;hop+=1
    if store: TK,TO,TH,TV,TF=[np.concatenate([q[j] for q in store]) for j in range(5)];TH=TH.astype('i1')
    win.append(uniq(np.concatenate([z['boa'],z['bia']])))
    if len(win)>90: win.popleft()
    if n%300==0: print(day.date(),len(MK),len(TK),len(H),round(time.time()-t0),flush=True)
r=pd.DataFrame(index=D)
for b in range(B):
    d=dl[:,:,b];net=tot[:,b]-selfv[:,b]
    DEL=np.zeros(N);LATE=np.zeros(N)
    for l in range(15):
        (DEL if l<3 else LATE)[l:]+=d[:N-l,l]
    mv=net-d[:,:3].sum(1);MOV=np.r_[0,0,mv[:-2]]
    r[f'tot{b}'],r[f'self{b}'],r[f'del{b}'],r[f'mov{b}'],r[f'late{b}'],r[f'house{b}'],r[f'orig{b}'],r[f'dust{b}']=tot[:,b],selfv[:,b],DEL,MOV,LATE,house[:,b],d[:,:3].sum(1),dust[:,b]
r['hub'],r['pool'],r['found'],r['ninp']=viaHub,viaPool,nfound,ninp
r.to_csv(sys.argv[1] if len(sys.argv)>1 else 'my_flows.csv');print('done',time.time()-t0)
