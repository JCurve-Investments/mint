"""Own learner written from the rules in learner.py's text, own rows from own books, own planted worlds."""
import io,contextlib,sys,math
with contextlib.redirect_stdout(io.StringIO()): from hist import P,swing,N
import numpy as np,pandas as pd
from numba import njit
D=len(P)//4; mid=P[::4]; st=(pd.Timestamp('2016-03-15')-pd.Timestamp('2015-07-21')).days; nd=(N)//4
r6=P[1:]/P[:-1]-1
def plain(q,start):                                   # original MINT book: no 200-day, no event trades
    v=swing(q); w=0.; e=pk=1.; H=np.zeros(len(q)); C=H.copy()
    for i in range(start,len(q)):
        if i>start: e*=1+w*(q[i]/q[i-1]-1); pk=max(pk,e)
        t=min(min(.4/(v[i]*365**.5),1)*(.5 if e<.85*pk else 1),.85) if q[i]>q[i-30] else 0.
        n=t if abs(t-w)>.2 or(t==0 and w>0) else w; C[i]=abs(n-w)*(.0008+.02*v[i]); H[i]=w=n
    return H,C
G=np.zeros(nd); W=np.zeros(nd)                        # day j = midnight j to j+1
for h in range(4):
    H,C=plain(P[:-1][h::4],st); a=np.concatenate([np.zeros(h),np.repeat(H,4)])[:N]; G+=(a*r6).reshape(nd,4).sum(1)/4-C[:nd]/4; W+=a.reshape(nd,4).mean(1)/4
q=mid[:nd]; v=swing(q); on=np.zeros(nd,bool); on[30:]=q[30:]>q[:-30]; s=np.full(nd,np.nan); s[30:]=(q[30:]/q[:-30]-1)/(v[30:]*30**.5); med=lambda x:pd.Series(x).rolling(500,min_periods=100).median().values
stormy=v>med(v); age=np.zeros(nd)
for i in range(1,nd): age[i]=age[i-1]+1 if on[i] else 0
young=(age>0)&(age<=10); k=np.flatnonzero(on); m=np.full(nd,np.nan); m[k]=med(s[k]); weak=on&(s<m); fo=np.r_[0,on[:-1]*(q[1:]/q[:-1]-1)]; losing=np.nan_to_num(pd.Series(fo).rolling(120).mean().values)<0
Cn=np.array([stormy,young,weak,losing,np.ones(nd,bool)]).T
j=np.arange(st+1,nd); GA,WA,UA,CA=G[j],W[j],.0008+.02*v[j],Cn[j-1]     # sized on the close one day before the row starts
Lc=np.array([0,0,1,1,2,2,3,3,4]); La=np.array([-.5,.15]*4+[-.5])
@njit(cache=True)
def Phi(x): return .5*math.erfc(-x/2**.5)
@njit(cache=True)
def prob(n,s,q):
    if n<2 or q<=0: return .5
    y=n/365; va=q/y**2; return Phi(s/y*math.sqrt(.0004/(.0004+va)/va))
@njit(cache=True)
def stren(p): return min(1.,max(0.,np.round((2*p-1)*4)/4))
@njit(cache=True)
def go(g,w,u,c,f,loss,equal,half):
    n=len(g); X=np.zeros(n); A_=np.full(n,-1); EV=[(0,0,0)]; EV.pop()
    nn=np.zeros(9); s=np.zeros(9); q=np.zeros(9); acts=np.zeros(9); tr=np.zeros(9); lt=np.full(9,-1); bar=np.zeros(9); tg=np.zeros(n); tcut=np.zeros((9,n)); nt=0; cu=np.zeros(9); this=0.
    act=-1; S=1.; tn=ta=ts=tq=cst=0.; looks=0; conf=False; ntr=0; trade=0; was=0.; SG=SG2=0.; held=0; dead=.1; var=-1.; m0=1.; gm=.5**(1/(half*365)) if half>0 else 1.
    for d in range(n):
        # act today with the state after row d-2
        mm=S if act>=0 and c[d,Lc[act]] else 1.; e0=g[d]-w[d]*f; pw=w[d-1] if d else 0.
        if w[d]==0: X[d]=(m0-1)*g[d]
        elif pw==0: X[d]=(mm-1)*e0
        else: X[d]=(mm-1)*e0-abs(mm-m0)*w[d]*u[d]
        m0=mm; A_[d]=act
        t=d-1
        if t<0: continue
        wt=w[t]; gt=g[t]-wt*f; al=max(SG,0.)/SG2 if held>=100 else 0.
        if wt>0 and was==0: trade+=1; this=0.; cu[:]=0.
        if wt==0 and was>0: tg[nt]=this; tcut[:,nt]=cu; nt+=1
        this+=g[t]
        for l in range(9):
            a=La[l]; now=wt>0 and c[t,Lc[l]]; bf=was>0 and t>0 and c[t-1,Lc[l]]; x=a*gt if now else 0.
            if wt>0 and was>0: x-=abs(a)*u[t]*abs((wt if now else 0.)-(was if bf else 0.))
            cu[l]+=x; e=x if l==8 else x-al*x*gt
            s[l]*=gm; q[l]*=gm; nn[l]=nn[l]*gm+1
            if wt>0 or x!=0: 
                s[l]+=e; q[l]+=e*e
                if now:
                    acts[l]+=1
                    if lt[l]!=trade: lt[l]=trade; tr[l]+=1
            if l==act: tn+=1; ta+=now; ts+=e; tq+=e*e; cst+=(e if equal else x)*(S-1)/a
        if wt>0:
            SG+=gt; SG2+=gt*gt; held+=1; var=gt*gt if var<0 else .994*var+.006*gt*gt
            if held>=60: z=max(-5.,min(5.,gt/math.sqrt(var+1e-12))); p=dead+(1-dead)/3650-dead/1825; k=math.exp(.052*z-.052**2/2); dead=p/(p+(1-p)*k)
        was=wt
        if act>=0:
            p=dead if act==8 else prob(nn[act],s[act],q[act]); why=0
            if act==8: why=1 if p<.5 else 0
            else:
                pt=prob(tn,ts,max(tq,ta*q[act]/max(acts[act],1)))
                if pt<=.2 and ta>=60: why=2
                elif cst<=-loss: why=3
                elif p<.5: why=4
                elif tn>750 and not conf: why=5
            if why: EV.append((t,act,why)); bar[act]=t+1+(0 if act==8 else 250); act=-1; S=1.
            else:
                if abs(2*p-1-(S-1)/La[act])>.2: S=1+La[act]*stren(p)
                if tn in(250,500,750) and not conf and tq>0 and 1-Phi(ts/math.sqrt(tq))<.05/3/(ntr*(ntr+1)): conf=True; EV.append((t,act,10))
        b=-1; bp=.8
        if act!=8 and dead>=.8: b=8; bp=dead
        elif act<0:
            for l in range(8):
                if bar[l]>t+1 or acts[l]<100 or tr[l]<10: continue
                p=prob(nn[l],s[l],q[l])
                if p>=.8 and p>=bp and nt>0:
                    o=np.argsort(-tg[:nt])[:max(3,int(np.round(.1*nt)))]; aa=bb=0.
                    for i in o:
                        if tg[i]>0: aa+=tg[i]; bb+=tcut[l,i]
                    if aa>0 and 1+bb/aa>=.9: b=l; bp=p
        if b>=0:
            if act>=0: EV.append((t,act,6))
            act=b; ntr+=1; conf=False; tn=ta=ts=tq=cst=0.; S=1+La[b]*stren(bp); EV.append((t,b,0))
    return X,A_,EV
def world(kind,seed,n=7300):
    rng=np.random.default_rng([seed,5,'none strong weak reversing'.split().index(kind)]); pick=lambda:(rng.integers(0,len(GA)-60,n//60+1)[:,None]+np.arange(60)).ravel()[:n]; i,k=pick(),pick(); g,w,u,c=GA[i].copy(),WA[i],UA[i],CA[k].copy(); ci=int(rng.integers(4)); y=np.arange(n)/365
    pts={'none':0*y,'strong':0*y+20,'weak':0*y+5,'reversing':np.where(y<10,20.,-20.)}[kind]; inn=w*c[:,ci]; out=w-inn; b=-.02/365/inn.mean(); g+=pts*(inn*b-out*b*inn.sum()/out.sum()); return g,w,u,c,ci,pts
def eq(x,g): return 36500*((g+x).mean()/(g+x).std()-g.mean()/g.std())*g.std()
if __name__=='__main__':
    f=.03/365; print('book: points a year',(36500*GA.mean()).round(1),'swing',(GA.std()*1910).round(1),'cond share of held',CA[WA>0].mean(0).round(2)); n=int(sys.argv[1]); O={'present':(.02,False,0.),'corrected':(.05,True,2.5),'no cost limit':(9.,False,0.),'equal-swing limit 5':(.05,True,0.)}
    for kd in 'none strong weak reversing'.split():
        base=None
        for nm,o in O.items():
            M=[];on5=[];on10=[];un=[];fp=[];thr=[];rem=np.zeros(11);ever=[]; rounds=0
            for sd in range(n):
                g,w,u,c,ci,pts=world(kd,sd); x,a,ev=go(g,w,u,c,f,*o); M.append(eq(x,g-w*f)); R=2*ci; on5.append(a[1825]==R); on10.append(a[3649]==R)
                fp.append(any(e[2]==10 and not((e[1]==R and pts[e[0]]>0)or(e[1]==R+1 and pts[e[0]]<0)) for e in ev)); mine=[e for e in ev if e[1]==R and e[2] in(2,3,4,5,6) and pts[e[0]]>0]; ever.append(any(e[1]==R and e[2]==0 for e in ev)); thr.append(any(e[2]==3 for e in mine))
                for e in mine: rem[e[2]]+=1
                if kd=='reversing' and on10[-1]: un.append(next(((e[0]-3650)/365*12 for e in ev if e[1]==R and e[0]>=3650 and 1<e[2]<7),999))
            M=np.array(M); base=M if base is None else base; dM=M-base
            print(f"{kd:9s} {nm:20s} money {M.mean():6.2f} less present {dM.mean():5.2f} ({dM.std()/n**.5:.2f}) in force 5y {np.mean(on5):.2f} 10y {np.mean(on10):.2f} false proof {np.mean(fp):.3f} | true lesson removals: trial/cost/all-days/looks/aside {(rem[2:7]/max(rem.sum(),1)).round(2)}, per world {rem.sum()/n:.2f}; worlds where cost limit ever removed it {np.mean(thr):.2f}",(f'undo months {np.median(un):.0f} in 4y {np.mean(np.array(un)<=48):.2f}' if un else ''),flush=True)
