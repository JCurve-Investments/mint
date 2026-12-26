"""Itemised copies of round4/final's three ledgers (eng._v2, eng.record, eng._ny). Same money, every cost on its own line. Paper research."""
import os,sys; os.environ['NUMBA_CACHE_DIR']='/tmp/eng_exec/nb'; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/mint/research/round4/final/code')
from cand import *
OUTX='/home/user/mint/research/engineer/exec/out/'
LINES='contract_fee btc_slippage coin_fee_exchange coin_fund_trades coin_fund_fee gold_trades gold_fund_fee funding_paid funding_received interest_owed tbill_deduction crash_idle exch_idle tbill_trades tickets moves_fee'.split()
PNL='coins contract gold crash bills'.split(); TURN='t_contract t_coin_exch t_coin_fund t_gold t_bills n_contract n_coin n_gold n_broker n_moves n_belowmin'.split()
JOBS='gold trend_funds coll_unhedged coll_hedged pair_funds crash exch_dollars reserve bills_free debt'.split()
X0=dict(mf=1.,ms=1.,ki=0.,di=0.,opp=0.,fundonly=0.,chk=1.,tbs=0.,uq=0.,us=0.,tick=0.,mvfee=0.,kdm=0.,minq=0.); XK=list(X0)
@njit(cache=True)
def _led(p,H,L,wb,vb,wg,pg,ses,ir,irg,fund,kd,storm,a,x):
    k,aS,aX,Dt,zc,zn,zg,zd,lo,hi,crash,pot,sh,hair,mm,delay,mult,cf,slip,sv,fcx,fck,both,ffee,gfee,gc,bor,ev,phi,evK,fa,fb=a
    mf,ms,ki,di,opp,fundonly,chk,tbs,uq,us,tick,mvfee,kdm,minq=x
    n=len(pg); R=np.zeros((n+1,4)); B=np.zeros((n,16)); PN=np.zeros((n,5)); TU=np.zeros((n,11)); J=np.zeros((n,10)); JM=np.zeros((n,4)); JM[:,0]=1e9; JM[:,1]=1e9
    T=1.; D=cx=ck=q=g=K=0.; due=-1; cl=0.; aS*=k; aX*=k; Dt*=k; zc*=k; zn*=k; zg*=k; zd*=k; lo*=k; hi*=k; fix=-1; covlow=9.; idmax=0.; done=0.
    cf*=mult*mf; fcx*=mult*mf; fck*=mult; both*=mult; gc*=mult; slip*=mult; sv*=mult; kf=max(1-.08*kdm,0.)
    for i in range(24*n):
        d=i//24; h=i%24; P=p[i]; G=g*pg[d-1] if d>0 else 0.; sm=ms*storm[d]; Tprev=T; ec=0.
        if h==0 and d>0:
            z=K*kd[d-1]*kf; PN[d,3]+=z; ii=K*irg[d-1]*ki; PN[d,4]+=ii; B[d,11]-=ii; K+=z+ii
            if ses[d-1]:
                E=T+D+K+(cx+ck)*P+G; t=.5*k*wg[d-1]*E
                if wg[d-1]!=(wg[d-2] if d>1 else 0.) or abs(G-t)>zg*E:
                    dt=t-G
                    if us>0: dt=np.round(dt/(us*E))*us*E
                    c=abs(dt)*gc*sm+(tick*E if dt!=0 else 0.); T-=dt+c; B[d,5]+=abs(dt)*gc*sm; TU[d,3]+=abs(dt)/E; TU[d,7]+=dt!=0
                    if dt!=0: B[d,14]+=tick*E; TU[d,8]+=1
                    G=G+dt; g=G/pg[d-1]
        if i==0: c=aS*fck*sm; ck=aS/P; T-=aS+c; B[d,3]+=c; due=0
        E=T+D+K+(cx+ck)*P+G; E1=E; tc=0.
        if h==0 and abs((cx+ck)*P-aS*E)>zc*E: tc=aS*E-(cx+ck)*P
        j=i//6; new=h%6==0 and wb[j]!=(wb[j-1] if j else 0.); isopp=False
        if opp>0 and tc==0. and new:
            S=(cx+ck)*P; off=aS*E-S; dC=.5*k*wb[j]*E-S-q*P
            if off*dC>0 and abs(off)>.005*E: tc=np.sign(off)*min(abs(off),abs(dC)); isopp=True
        if tc!=0.:
            c=abs(tc)*both*sm; T-=c; B[d,3]+=c
            if tc<0:
                y=0. if fundonly>0 else min(-tc,max(cx*P-aX*E,0.)); z=min(-tc-y,ck*P); y=min(-tc-z,cx*P); cx-=y/P; D+=y-y*fcx; ck-=z/P; T+=z-z*fck*sm; tc=-(y+z)
            else: y=0. if fundonly>0 else min(tc,max(D,0.)); z=min(tc-y,max(T+K,0.)); cx+=y/P; D-=y*(1+fcx); ck+=z/P; T-=z*(1+fck*sm); tc=y+z
            B[d,2]+=y*fcx; B[d,3]+=z*fck*sm; TU[d,1]+=y/E; TU[d,2]+=z/E; TU[d,6]+=1
            if z>0: T-=tick*E; B[d,14]+=tick*E; TU[d,8]+=1
        if h%6==0 or i==fix:
            S=(cx+ck)*P; X=.5*k*wb[j]*E; nw=new or i==fix; gap=S-tc+q*P-X
            if nw or tc!=0. or (h==0 and abs(gap)>zn*E):
                if not nw and abs(gap)<=zn*E: X=S-tc+q*P
                t=X-S-q*P
                if uq>0: t=np.round(t/(uq*E))*uq*E
                if minq>0 and abs(t)<minq*E:
                    if t!=0: TU[d,10]+=1
                    t=0.
                net=abs(t+tc); a1=abs(t)*cf; a2=net*(slip+sv*vb[j])*sm; D-=a1+a2; B[d,0]+=a1; B[d,1]+=a2; q+=t/P; TU[d,0]+=abs(t)/E; TU[d,5]+=t!=0
        if h==0 and due<0 and d%int(chk)==0 and (abs(D-Dt*E)>zd*E or cx*P<lo*E or cx*P>hi*E): due=i+int(delay)
        if due>=0 and i>=due:
            due=-1
            if abs(D-Dt*E)>zd*E:
                t=D-Dt*E
                if t<0: t=-min(-t,max(T+K,0.))
                T+=t; D-=t; TU[d,9]+=1; T-=mvfee*E; B[d,15]+=mvfee*E
            if cx*P<lo*E or cx*P>hi*E:
                t=aX*E-cx*P; t=min(t,ck*P,max(T+K,0.)); a1=abs(t)*fcx; a2=abs(t)*(fck+both)*sm; cx+=t/P; ck-=t/P; T-=a1+a2; B[d,2]+=a1; B[d,3]+=a2; TU[d,1]+=abs(t)/E; TU[d,2]+=abs(t)/E; TU[d,9]+=1; T-=mvfee*E+tick*E; B[d,15]+=mvfee*E; B[d,14]+=tick*E; TU[d,8]+=1
        if h==0 and crash>0:
            buy=max(.5*k*wg[d]*E-G,0.) if ses[d] else 0.; t=max(min(crash*E,T+K+min(D,0.)-buy-.01*E),0.)
            if t<K-.01*E or t>K+.01*E or (t<K and T<0): T+=K-t; K=t; TU[d,9]+=1; T-=mvfee*E; B[d,15]+=mvfee*E
        E=T+D+K+(cx+ck)*P+G
        if tbs>0 or tick>0:                                                  # T-bill shares bought or sold to pay for the above
            dT=abs(T-Tprev)
            if i>0 and dT>.0005*E: c=dT*tbs+tick*E; T-=c; B[d,13]+=dT*tbs; B[d,14]+=tick*E; TU[d,4]+=dT/E; TU[d,8]+=1
        else: TU[d,4]+=abs(T-Tprev)/E if i>0 else 0.
        E=T+D+K+(cx+ck)*P+G
        if h==0:
            if d>0: done+=PN[d-1].sum()-B[d-1].sum()+B[d-1,11]+B[d-1,12]
            R[d,0]=E; R[d,1]=cl; R[d,3]=E-1-done-(PN[d].sum()-B[d].sum()+B[d,11]+B[d,12])      # audit: nothing unexplained
        # jobs at this hour, after the orders: every dollar once
        S=(cx+ck)*P; hd=min(S,max(-q*P,0.)); un=S-hd; tf=min(ck*P,un); cu=un-tf; ch=cx*P-cu; pf=ck*P-tf; Tp=max(T,0.); need=min(Tp,.5*aX*E)
        J[d,0]+=G/E/24; J[d,1]+=tf/E/24; J[d,2]+=cu/E/24; J[d,3]+=ch/E/24; J[d,4]+=pf/E/24; J[d,5]+=K/E/24; J[d,6]+=max(D,0.)/E/24; J[d,7]+=need/E/24; J[d,8]+=(Tp-need)/E/24; J[d,9]+=(min(D,0.)+min(T,0.))/E/24
        idm=abs((G+tf+cu+ch+pf+K+max(D,0.)+Tp+min(D,0.)+min(T,0.))/E-1); idmax=max(idmax,idm); JM[d,0]=min(JM[d,0],T/E); JM[d,1]=min(JM[d,1],min(min(min(G,tf),min(cu,ch)),min(pf,K))/E); JM[d,2]+=(T<.5*aX*E)/24; JM[d,3]=idmax
        # the hour
        if q!=0.:
            for xx in(H[i],L[i]):
                if q!=0.:
                    cv=(hair*cx*xx+D+q*(xx-P))/(abs(q)*xx); 
                    if d>1626: covlow=min(covlow,cv)
                    if hair*cx*xx+D+q*(xx-P)<mm*abs(q)*xx: z=q*(xx-P)-.01*abs(q)*xx; D+=z; PN[d,1]+=z; q=0.; cl+=1; fix=i+1
            z=q*(p[i+1]-P); D+=z; PN[d,1]+=z
        PN[d,0]+=(cx+ck)*(p[i+1]-P)
        if h==23: PN[d,2]+=g*(pg[d]-(pg[d-1] if d>0 else 0.)) if g!=0 else 0.
        z=q*P*fund[d]/8760; D-=z; B[d,7]+=max(z,0.); B[d,8]+=min(z,0.); r=ir[d]; rg=irg[d]
        if T>0: PN[d,4]+=T*rg/24; B[d,10]+=T*(rg-r)/24; T+=T*r/24
        else: z=T*(r+bor/365)/24; T+=z; B[d,9]-=z
        B[d,11]+=K*rg/24
        if D<0: z=D*(r/24+bor/8760); D+=z; B[d,9]-=z
        else: z=D*rg*di/24; D+=z; PN[d,4]+=z; B[d,12]+=D*rg/24-z
        a1=ck*P*ffee/8760*mult; a2=G*gfee/8760*mult; T-=a1+a2; B[d,4]+=a1; B[d,6]+=a2
        R[d,2]=E
    R[n,0]=T+D+K+(cx+ck)*p[24*n]+g*pg[n-1]; R[n,1]=cl; R[n,2]=R[n,0]; R[n,3]=covlow
    return R,B,PN,TU,J,JM
def grossir(ded=0.):
    x=pd.to_numeric(rd('/tmp/ext/dtb3.csv').iloc[:,0],errors='coerce').dropna().reindex(pd.date_range('2009-01-02','2025-06-30')).ffill(); return np.maximum(x/100-ded,0).reindex(DAYS).values/365
IRG=grossir()
ONE=np.ones(ND)
def led(M,I,storm=None,ded=None,**kw):
    a=P0|{k:v for k,v in kw.items() if k in P0}; x=X0|{k:v for k,v in kw.items() if k in X0}; assert set(kw)<=set(P0)|set(X0),kw
    ir=M.ir if ded is None else grossir(ded)
    R,B,PN,TU,J,JM=_led(M.p,M.H,M.L,I.wb,I.vb,I.wg,I.pg,I.ses,ir,IRG,M.fund,M.kd,ONE if storm is None else storm,tuple(float(a[q]) for q in P0),tuple(float(x[q]) for q in XK))
    E=R[:-1,0]; ds=lambda z,c:pd.DataFrame(z/E[:,None],DAYS,columns=c); g=lambda z,c:pd.DataFrame(z,DAYS,columns=c)
    return NS(r=pd.Series(R[1:,0]/R[:-1,0]-1,DAYS),E=R[:,0],bill=ds(B,LINES),pnl=ds(PN,PNL),turn=g(TU,TURN),jobs=g(J,JOBS),jm=JM,cov=R[-1,3],audit=np.abs(R[:-1,3]/R[:-1,0]).max(),closed=R[-1,1],Bd=B,PN=PN)
def record_x(M,I,mf=1.,ms=1.,storm=None,pair=.01,goldc=.0032,gsv=.02,gfee=.004,ir=None,mult=1.):
    """eng.record with its costs apart"""
    st=ONE if storm is None else storm; ir=M.ir if ir is None else ir; p=M.p[::6]; r=p[1:]/p[:-1]-1; w=I.wb; f=np.repeat(M.fund,4)/1460; dw=np.abs(np.diff(w,prepend=0)); s4=np.repeat(st,4)
    rg=np.r_[0,I.pg[1:]/I.pg[:-1]-1]; G0=np.r_[0,I.wg[:-1]]; day=p[4::4]/p[:-1:4]-1; w0=w[::4]; x=.5*w0*day+.5*G0*rg; fee=.0005*mf; sl=(.0003+.02*I.vb)*ms*s4; gs=(goldc+gsv*I.vg)*ms*st; rb=np.abs(w0*(day-x)); rgx=I.ses*np.abs(G0*(rg-x)); dg=np.abs(I.wg-G0)
    L=dict(contract_fee=.5*(dw*fee).reshape(-1,4).sum(1)+.5*rb*fee,btc_slippage=.5*(dw*sl).reshape(-1,4).sum(1)+.5*rb*sl[::4],pair_flat=np.full(ND,.5*pair*mf/365),gold_trades=.5*(dg+rgx)*gs,gold_fund_fee=.5*G0*gfee/365,funding=.5*((w-.75)*f).reshape(-1,4).sum(1),tbill_deduction=.5*(1-G0)*(IRG-ir),exch_idle=np.full(ND,.125)*IRG)
    six=.5*(w*r-(w-.75)*f-pair*mf/1460-dw*(fee+sl)); six[3::4]+=.5*(G0*rg-dg*gs+(1-G0)*ir-G0*gfee/365)-.5*(rb*(fee+sl[::4])+rgx*gs)
    d=pd.Series(np.prod(1+six.reshape(-1,4),1)-1,DAYS); return NS(r=d,bill=pd.DataFrame(L,DAYS),turn=pd.DataFrame(dict(t_contract=.5*dw.reshape(-1,4).sum(1)+.5*rb,t_gold=.5*(dg+rgx),n_contract=(dw>0).reshape(-1,4).sum(1)+(rb>0),n_gold=1*((dg+rgx)>0)),DAYS))
@njit(cache=True)
def _nyh(dv,m,v,ses,ma,brake,f):
    n=len(f); o=np.zeros(n); h=0.; e=k=1.; pl=False
    for i in range(n):
        if i: e*=1+h*(f[i]/f[i-1]-1); k=max(k,e)
        if ses[i] and i>=30:
            lo=ma and m[i]==m[i] and dv[i]<m[i]; br=e<(1-brake)*k; w=0. if not dv[i]>dv[i-30] else min(min(.4/(v[i]*365**.5),1.)*(.5 if br else 1.)*(.5 if lo else 1.),.85)
            if abs(w-h)>.2 or (w==0 and h>0) or (ma and lo!=pl and w!=h): h=w
            pl=lo
        o[i]=h
    return o
@njit(cache=True)
def _nyl(f,hh,v,wg,vg,pg,ses,ir,irg,storm,fc,sl,sv,ffee,gfee,gc):
    n=len(f); o=np.zeros(n); B=np.zeros((n,7)); TU=np.zeros((n,4)); J=np.zeros((n,3)); E=1.; b=g=0.; lg=0.; lh=0.
    for i in range(n):
        e0=E
        if i: rb=f[i]/f[i-1]-1; rg=pg[i]/pg[i-1]-1; c=E-b-g; B[i,4]=c*(irg[i]-ir[i])/E; B[i,2]=b*ffee/365/E; B[i,3]=g*gfee/365/E; E+=b*rb+g*rg+c*ir[i]-(b*ffee+g*gfee)/365; b*=1+rb; g*=1+rg
        if ses[i] and i>=30:
            t=.5*hh[i]*E-b
            if hh[i]!=lh or abs(t)>.02*E: s=(sl+sv*v[i])*storm[i]; B[i,0]=abs(t)*fc/E; B[i,1]=abs(t)*s/E; TU[i,0]=abs(t)/E; TU[i,2]=1; E-=abs(t)*(fc+s); b+=t; lh=hh[i]
            t=.5*wg[i]*E-g
            if wg[i]!=lg or abs(t)>.02*E: B[i,5]=abs(t)*gc*storm[i]/E; TU[i,1]=abs(t)/E; TU[i,3]=1; E-=abs(t)*gc*storm[i]; g+=t; lg=wg[i]
        J[i,0]=b/E; J[i,1]=g/E; J[i,2]=(E-b-g)/E; o[i]=E/e0-1
    return o,B,TU,J
def core_h(M,I): d,f,l=ny(M); v=np.nan_to_num(evol(d),nan=.04); m=pd.Series(d).rolling(200).mean().values; return NS(d=d,f=f,v=v,h=_nyh(d,m,v,I.ses,True,.15,f))
def core(M,I,C=None,hh=None,wg=None,mf=1.,ms=1.,storm=None,ffee=.0025,gfee=.001,ir=None,ki=0.,kdm=0.):
    C=C or core_h(M,I); ir=M.ir if ir is None else ir; st=ms*(ONE if storm is None else storm); o,B,TU,J=_nyl(C.f,C.h if hh is None else hh,C.v,I.wg if wg is None else wg,I.vg,I.pg,I.ses,ir,IRG,st,.0005*mf,.0003,.02,ffee,gfee,.0005)
    r=pd.Series(.6*o+.2*M.res+.1*ir+.1*M.kd*max(1-.08*kdm,0)+.1*ki*IRG,DAYS); b=.6*pd.DataFrame(B[:,[0,1,2,3,4,5]],DAYS,columns=['fund_commission','btc_slippage','coin_fund_fee','gold_fund_fee','tbill_deduction','gold_trades']); b['tbill_deduction']+=.1*(IRG-ir); b['crash_idle']=.1*IRG*(1-ki)
    return NS(r=r,bill=b,turn=pd.DataFrame(dict(t_coin_fund=.6*TU[:,0],t_gold=.6*TU[:,1],n_coin=TU[:,2],n_gold=TU[:,3]),DAYS),jobs=pd.DataFrame(dict(gold=.6*J[:,1],trend_funds=.6*J[:,0],bills_free=.6*J[:,2]+.1,crash=.1,reserve_fund=.2),DAYS))
CAND={'1':('m',None),'2':('m',dict(crash=0)),'3':('l',None),'4':('l',dict(k=.9)),'5':('l',{}),'6':('e',{})}
def go(M,I,n,**k):
    """one candidate; k: ledger settings common to all (mf, ms, storm, delay, ...)"""
    b,s=CAND[n]
    if n=='1': return record_x(M,I[b],mf=k.get('mf',1.),ms=k.get('ms',1.),storm=k.get('storm'))
    if n=='3': return core(M,I[b],C=I.get('C'),mf=k.get('mf',1.),ms=k.get('ms',1.),storm=k.get('storm'),kdm=k.get('kdm',0.))
    return led(M,I[b],**(s|k))
yrs=len(pd.date_range(A,Z))/365
def pts(b): return 100*b[A:Z].sum()/yrs
_ix=cb(2004,2000)
def err(x,y): z=36500*(np.log1p(x[A:Z].values)-np.log1p(y[A:Z].values)); return z.mean(),z[_ix].mean(1).std()
