"""Runs versions and switches in worlds. python3 -B run.py <job> <bank> <histories> <part> <parts>   -> out/raw_<job>_<bank>_<part>.csv"""
from base import *
import time,json
CI,CC,CT,CQ,CD=[eng.COL.index(k) for k in('E','closed','turnb','T','D')]; CO=eng.COL.index('cost')
VER={'1':None,'2':dict(ma=False,ev=False,crash=0.),'3':dict(core=1,ev=False),'4':dict(ev=False,k=.9),'5':dict(ev=False),'6':{}}
@njit(cache=True)
def floor365(x,c,d,m,cost):
    n=len(x); o=np.empty(n); W=1.; h=np.ones(n+1); k=min(1.,m*d)
    for i in range(n):
        r=c[i]+k*(x[i]-c[i]); W*=1+r; h[i+1]=W; pk=h[max(0,i+1-365):i+2].max(); kd=k*(1+x[i])/(1+r); kn=max(0.,min(1.,m*(1-(1-d)*pk/W))); z=cost*abs(kn-kd); W*=1-z; h[i+1]=W; o[i]=(1+r)*(1-z)-1; k=kn
    return o
BO=('D','T','E','L1','L2','flat','brake')
def late(I,bad):
    w=I.wb.copy(); b4=np.repeat(bad,4); w[1:]=np.where(b4[1:],I.wb[:-1],I.wb[1:]); I.wb=w; g=I.wg; s=np.flatnonzero(I.ses); y=g[s].copy(); y[1:]=np.where(bad[s][1:],g[s][:-1],g[s][1:]); q=np.searchsorted(s,np.arange(len(g)),'right')-1; I.wg=np.where(q>=0,y[np.maximum(q,0)],0.); return I
def one(M,x,ver,sw,cache):
    """daily returns, extra dict. sw: switches, see PREREG"""
    if ver=='1':
        I=_in(M,x,dict(ma=False,ev=False),cache); r=eng.record(M,I,x['mult'])[0].values.copy()
        if x['hurt'] is not None: r-=(x['hurt']-1)*(r-eng.record(M,I,2.)[0].values)
        e0=int(x['ev'].get('ev',-1))
        if e0>=0: r[e0//24]=(1+r[e0//24])*.5-1
        return r,{}
    a=VER[ver]|sw; I=_in(M,x,a,cache); mult=x['mult']*a.get('mult',1.); hurt=x['hurt']; f=M.fund
    if 'fund' in a: M=NS(**vars(M)); M.fund=np.full_like(M.fund,a['fund'])
    ir=M.ir; e={}; cr=None; crash=a.get('crash',.10)
    if a.get('C1'): big=I.wb[::4]>.5; cr=np.where(big,.05,crash)
    if a.get('core'):
        k={b:a[b] for b in BO if b in a}; K=dict(ma=a.get('ma',True),ev=a.get('ev',True),hourly=a.get('hourly',False),bad=np.ones(DT,bool) if (x['late'] or a.get('late')) else x['bad'],res=a.get('res',.2),cr=crash if cr is None else cr,**k)
        r,W,G=core(M,I,mult=mult,full=True,**K)
        if hurt is not None: r=r-(hurt-1)*(r-core(M,I,mult=2.*mult,**K))
        if x['ev']: r=r.copy(); r[int(x['ev']['ev'])//24]-=.1*float(x['ev']['evK'])
        e=dict(closed=0,turn=0.,cash=0.,use=60*np.mean((W+G)[S0:]))
    else:
        S=None; Sv=a.get('S',.375)
        if a.get('P1'): c=np.r_[0,np.cumsum(f)]; n=len(f); j=np.arange(n); b=np.maximum(j-30,0); m=np.where(j>0,(c[j]-c[b])/np.maximum(j-b,1),.03); S=np.where(m>ir*365,.375,.30)
        L=ledger(M,I,S,cr,bool(a.get('refill')),**(dict(k=a.get('k',1.),coins=Sv,crash=crash,mult=mult)|x['ev']))
        E=L[:,CI]; r=E[1:]/E[:-1]-1
        if hurt is not None: r=r-(hurt-1)*np.diff(L[:,CO])/E[:-1]
        e=dict(closed=L[-1,CC]-L[S0,CC],turn=(L[-1,CT]-L[S0,CT])/(len(r)-S0)*365,use=100*np.mean(((np.abs(L[:,5]+L[:,6]+L[:,7])+L[:,8])/E)[S0:-1]),cash=100*((L[:,CQ]+np.minimum(L[:,CD],0))/E)[S0:].min(),cost=100*np.mean(np.diff(L[S0:,CO])/E[S0:-1])*365)
    if a.get('S2'): r=np.r_[r[:S0],floor365(r[S0:],ir[S0:],.15,5.5,.001)]
    return r,e
def _in(M,x,a,cache):
    k=(a.get('ma',True),a.get('ev',True),a.get('hourly',False),a.get('always',False),a.get('nob',False),a.get('nog',False),a.get('late',0))+tuple(a.get(b,OPT[b]) for b in BO)+tuple(a.get(b) for b in('look','slow','tgt'))
    if k not in cache:
        o={b:a[b] for b in BO+('look','slow','tgt') if b in a}; gk=('g',k[1],o.get('brake',.15),o.get('D',0))
        if gk not in cache: cache[gk]=goldpart(M,k[1],**o)
        I=inputs(M,k[0],k[1],k[4],k[5],k[2],cache[gk],k[3],**o); bad=np.ones(DT,bool) if (x['late'] or k[6]) else x['bad']; cache[k]=late(I,bad) if bad is not None else I
    return cache[k]
# ------------------------------------------------ job lists: name -> (version, switches)
PARTS={'no Bitcoin trend':dict(nob=True),'no gold trend':dict(nog=True),'no 200-day rule':dict(ma=False),'no brake':dict(brake=9.),'old brake':dict(ev=False),'fixed size':dict(flat=.55),'always hold':dict(always=True),'no crash orders':dict(crash=0.),'no funding':dict(fund=0.),'orders 6 h late':dict(late=1),'no costs':dict(mult=0.)}
CORR={'P1':dict(P1=1),'D1':dict(D=1),'D2':dict(D=2),'T1':dict(T=1),'E1':dict(E=.5),'C1':dict(C1=1),'C2':dict(S=.30),'I1':dict(hourly=True),'L1':dict(L1=1),'L2':dict(L2=1),'S1':dict(refill=1),'S2':dict(S2=1),'T2':dict(T=2),'OP':dict(P1=1,refill=1)}
JOBS={'level1':{'1':('1',{}),'2':('2',{}),'3':('3',{}),'4':('4',{}),'5':('5',{}),'6':('6',{})}|{'part '+k:('6',v) for k,v in PARTS.items()}|{'no reserve':('3',dict(res=0.))}|{k:('6',v) for k,v in CORR.items()}}
JOBS['cycle2']={'6':('6',{}),'2':('2',{}),'T2':('6',CORR['T2']),'T1':('6',CORR['T1']),'no 200':('6',dict(ma=False)),'OP':('6',CORR['OP'])}
def _evo(i):
    f=os.path.dirname(os.path.abspath(__file__))+f'/out/evolved_{i}.json'; return json.load(open(f))['switches'] if os.path.exists(f) else {}
N2=dict(ma=False); FROZEN={'6':('6',{}),'2':('2',{}),'N2':('6',N2),'T1':('6',CORR['T1']),'E1':('6',CORR['E1']),'EN':('6',CORR['E1']|N2),'OP':('6',CORR['OP']),'GC':('6',dict(look=19,tgt=.42,brake=.17,E=.38,crash=.10,ma=False))}
JOBS['dev']=FROZEN|{f'G{i}':('6',_evo(i)) for i in(1,2,3)}
JOBS['hidden']=JOBS['dev']|{'1':('1',{}),'3':('3',{}),'4':('4',{}),'5':('5',{})}
L2S={'':{},'B':dict(ev=True),'E':dict(E=.5),'O':dict(P1=1,refill=1)}
JOBS['level2']={'1':('1',{}),'5':('5',{})}|{v+k:(v,o) for v in '2346' for k,o in L2S.items() if not (v=='3' and k=='O') and not (v=='6' and k=='B')}|{'R'+v:(v,dict(ev=True,E=.5)|({} if v=='3' else dict(P1=1,refill=1))) for v in '2346'}
JOBS['future']={k:JOBS['level2'][k] for k in('1','2','3','4','5','6','R2','R3','R4','R6')}
JOBS['future2']=JOBS['future']; JOBS['repair']={k:v for k,v in JOBS['level1'].items() if k in list('123456') or k.startswith('part') or k in('no reserve','T1','E1','OP','I1','D1','S2')}|{'GC':FROZEN['GC']}
def own(c): return c[-1] if c[0]=='R' else c[0]
REF={'no reserve':'3','2':'2','3':'2','4':'2','5':'2','1':'2'}
def stats(R,F,EX,names,ref=REF,base='6'):
    """R [history,name,day]; rows with the difference at equal swing against the reference"""
    out=[]; n=len(R); sw=lambda y:(y-F).std(); C={}
    for j,c in enumerate(names):
        b=names.index(ref.get(c,base)); r=R[:,j]; q=R[:,b]; s=sw(q)/sw(r) if sw(r)>1e-9 else 1.; y=scaled(r,F,s); a,ab=cagr(r),cagr(q); d=cagr(y)-ab; fl=fall(r); fy=fall(y); fb=fall(q); Y=r[:,:N3//365*365].reshape(n,-1,365); yr=np.expm1(np.log1p(Y).sum(-1)); mo=np.expm1(np.log1p(r[:,:N3//28*28]).reshape(n,-1,28).sum(-1)); es=-100*np.sort(mo,1)[:,:max(mo.shape[1]//20,1)].mean(1)
        out.append(dict(name=c,ref=names[b],n=n,ret=a.mean(),ret_med=np.median(a),ret10=np.quantile(a,.1),fall_med=np.median(fl),fall90=np.quantile(fl,.9),fall_max=fl.max(),es_month=es.mean(),years_up=100*(yr>0).mean(),loss=100*(a<0).mean(),tbill=cagr(F).mean(),swing=100*sw(r)*365**.5,scale=s,eq=d.mean(),eq_err=d.std(ddof=1)/n**.5,eq_fall=(fy-fb).mean(),eq_fall_err=(fy-fb).std(ddof=1)/n**.5,raw=(a-ab).mean(),raw_fall=(fl-fb).mean(),**{k:float(np.nanmean([z[j].get(k,np.nan) for z in EX]+[np.nan])) if any(z[j].get(k,np.nan)==z[j].get(k,np.nan) for z in EX) else np.nan for k in('closed','turn','cost','use','capture','up','side','down','under')},cash=float(min([z[j].get('cash',0.) for z in EX]))))
    return out
def measures(r,M):
    """winner capture: share of Bitcoin's best tenth of 28-day windows earned, against half the account held in Bitcoin; yearly pace by Bitcoin's 91-day spans; longest days under water"""
    b=M.p[24*S0::24]; l=np.log1p(r); n=len(r)//28; B=np.log(b[28:28*n+1:28]/b[:28*n:28]); Q=l[:28*n].reshape(n,28).sum(1); t=B>=np.quantile(B,.9); cap=100*Q[t].sum()/(.5*B[t].sum()) if B[t].sum()>0 else 0.
    n=len(r)//91; B=b[91:91*n+1:91]/b[:91*n:91]-1; Q=l[:91*n].reshape(n,91).sum(1)*4*100; f=lambda m:float(Q[m].mean()) if m.any() else np.nan
    e=np.r_[0,np.cumsum(l)]; u=e<np.maximum.accumulate(e)-1e-12; i=np.arange(len(e)); last=np.maximum.accumulate(np.where(~u,i,0)); return dict(capture=cap,up=f(B>.15),side=f(np.abs(B)<=.15),down=f(B<-.15),under=float((i-last).max()))
def world(make,w,g,n,job,h0=0,jobs=JOBS):
    names=list(jobs[job]); R=np.empty((n,len(names),N3)); F=np.empty((n,N3)); EX=[]
    for h in range(n):
        M,x=make(w,g,h0+h); c={}; z=[]
        for j,k in enumerate(names): r,e=one(M,x,*jobs[job][k],c); R[h,j]=r[S0:]; z.append(e|measures(r[S0:],M))
        F[h]=M.ir[S0:]; EX.append(z)
    return stats(R,F,EX,names) if job not in('level2','future','future2') else stats(R,F,EX,names,{c:own(c) for c in names})
if __name__=='__main__':
    import worlds; job,bank,n,p,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); T_=[(w,g) for w in worlds.ALL for g in(1,2)][p::k]; O=[]; os.makedirs('out',exist_ok=True)
    for w,g in T_: O+=[dict(family=worlds.FAM[w],world=w,gen=g)|q for q in world(lambda *a:worlds.make(*a,bank),w,g,n,job)]
    pd.DataFrame(O).to_csv(f'/tmp/w/raw_{job}_{bank}_{p}.csv',index=False)
