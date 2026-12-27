"""The candidates of the past: daily returns, lows inside the day, who holds what."""
from eng import *
NAMES={'1':'Best MINT original','2':'Refined Best MINT','3':'Refined CORE, no insurance fund','3b':'Refined CORE with insurance fund (not accessible)','4':'Refined GROWTH','5':'Full trend + crash orders','5b':'Full trend + crash orders, .30 coins','6':'Full trend + crash orders, corrected brake','7a':'Candidate 5 in a 10% floor','7b':'Candidate 5 in a 15% floor','8':'Candidate 5b + new-contract shorts (lead)','9':'Rival: smaller refined MINT + 200-day'}
V2={'2':('m',dict(crash=0)),'4':('l',dict(k=.9)),'5':('l',{}),'5b':('l',dict(S=.30)),'6':('e',{}),'8':('l',dict(S=.30,pot=.05,sh=.0025)),'L':('l',dict(crash=0)),'E':('e',dict(crash=0))}
def allin(M,**k): return dict(m=inputs(M,**k),l=inputs(M,True,**k),e=inputs(M,True,True,**k))
def frame(R):
    """shares of the account at the start of each day, from a version 2 ledger"""
    q=R.iloc[:-1]; E=q.E; z=pd.DataFrame(dict(net=(q.cx+q.ck+q.q)/E,gold=q.G/E,K=q.K/E,exch=(q.cx+q.D.clip(lower=0))/E,short=-q.q/E,cx=q.cx/E,D=q.D/E,keep=q.ck/E,bills=q['T']/E,pot=q.N/E,res=0.,ins=0.)); z['broker']=z.keep+z.gold+z.bills; return z
def past(M,I=None,share9=.6,only=None,ev=None,gross=False,sh=.0025):
    """dict name -> NS(r, low, z). ev: extra ledger settings (scenario)."""
    I=I or allin(M); ev=dict(ev or {}); O={}; g=dict(mult=0.) if gross else {}; want=lambda n:only is None or n in only
    fz=(int(ev['fa'])//24,int(ev['fb'])//24) if 'fa' in ev else None
    if want('1'):
        i=NS(**vars(I['m'])); 
        if fz: i.wg=i.wg.copy(); i.wg[fz[0]:fz[1]]=i.wg[max(fz[0]-1,0)]
        r,low=record(M,i,0. if gross else 1.); r=r.copy()
        if ev.get('ev',-1)>=0: r.iloc[int(ev['ev'])//24]=(1+r.iloc[int(ev['ev'])//24])*(1-.5)-1
        w=pd.Series(I['m'].wb[::4],DAYS)*.5; G=pd.Series(np.r_[0,I['m'].wg[:-1]],DAYS)*.5; O['1']=NS(r=r,low=low,z=pd.DataFrame(dict(net=w,gold=G,K=0.,exch=.5,short=.375-w,cx=0.,D=.5,keep=0.,bills=.5-G,pot=0.,res=0.,ins=0.,broker=.5),DAYS))
    for n,(b,k) in V2.items():
        if want(n) or (n=='5' and (want('7a') or want('7b'))) or (n=='L' and want('9')):
            k=dict(k)|ev|g; 
            if n=='8': k['sh']=sh
            R=v2(M,I[b],**k); O[n]=NS(r=ret(R),low=np.minimum(R['low'].values[1:]-1,0),z=frame(R),R=R)
    if want('3') or want('3b'):
        c=fundtrend(M,I['l'],mult=0. if gross else 1.,fz=fz); kd=M.kd*.1
        if ev.get('ev',-1)>=0: kd=kd.copy(); kd[int(ev['ev'])//24]-=.1*float(ev.get('evK',0))
        for n,e in(('3',M.ir),('3b',M.cat)):
            z=pd.DataFrame(dict(net=.6*c.W,gold=.6*c.G,K=.1,exch=0.,short=0.,cx=0.,D=0.,keep=.6*c.W,bills=.6*(1-c.W-c.G)+(.1 if n=='3' else 0),pot=0.,res=.2,ins=0. if n=='3' else .1),DAYS); z['broker']=z.keep+z.gold+z.bills+z.res+z.ins; O[n]=NS(r=pd.Series(.6*c.r+.2*M.res+.1*e+kd,DAYS),low=.6*c.low+.1*M.km,z=z)
    ir=M.ir
    for n,d in(('7a',.10),('7b',.15)):
        if want(n): O[n]=floored(O['5'],ir,d)
    if want('9'): x=O['L']; O['9']=NS(r=ir+share9*(x.r-ir),low=share9*x.low,z=mix(x.z,share9))
    return O
def mix(z,k): z=z.mul(k,axis=0); z['bills']+=1-k; z['broker']+=1-k; return z
def floored(x,ir,d,a=None):
    """the floor starts fresh at the window's first day (a) so that an old high does not matter"""
    i0=DAYS.get_loc(T(a or A)); r,K=x.r.values.copy(),np.ones(ND); r[i0:],K[i0:]=floor(x.r.values[i0:],ir[i0:],d); return NS(r=pd.Series(r,DAYS),low=x.low*K,z=mix(x.z,pd.Series(K,DAYS)),K=K)
def stress(z):
    """instant loss, share of the account: A Bitcoin -50%; G with gold -15%; C crash book full and halved; X one exchange lost in the same hour; X2 both"""
    a=.5*z.net; g=.15*z.gold; c=.5*z.K; one=(.5*(.5*z.cx+z.D+.5*z.short)).clip(lower=0) if (z.cx!=0).any() else (z.exch-.5*z.net.clip(lower=0))*(z.exch>0); return pd.DataFrame(dict(A=a,gold=g,crash=c,ex=one+z.K/6,ex2=(2*one if (z.cx!=0).any() else one)+z.K/3))
