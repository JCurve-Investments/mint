"""My made-up markets: random-length blocks of real days since 2016 (six-hour moves kept inside the day), the pool mean removed (v1 removed each block's own mean, which plants reversal: 30-day Sharpe -1.9 with no edge; kept as synth_v1_bridge.csv, not used), block sign flipped at random, then a drift that jumps between up / flat / down spells.
Funding = fitted to real funding on the past 30-day move + slow noise. Bills = a real stretch. Crash money earns bills (same for every version). Counted: 1,095 days after 420."""
from mysim import *
import sys
from multiprocessing import Pool
M0=realM('real'); a0=int(np.flatnonzero(DAYS=='2016-01-01')[0]); X=np.diff(np.log(M0['p'])).reshape(N,4); U=np.log(M0['hi']/M0['p'][:-1]).reshape(N,4); mu=X[a0:].sum(1).mean()
gc=pd.Series(M0['gp'],M0['g'].index).reindex(DAYS).ffill().values; GR=np.r_[0,np.diff(np.log(gc))]; OPN=DAYS.isin(M0['g'].index); mg=GR[a0:].sum()/OPN[a0:].sum()
P=M0['p'][:-1:4]; ff=M0['fund_real'].values; j=np.flatnonzero(~np.isnan(ff)); m30=np.r_[np.zeros(30),np.log(P[30:]/P[:-30])]; B_,A_=np.polyfit(m30[j],ff[j],1); RESF=ff[j]-A_-B_*m30[j]; NSD=pd.Series(RESF).rolling(20).mean().std(); WU,NC=420,1095; L=WU+NC
def make(w,seed,cheap=0.):
    g=np.random.default_rng([w,seed]); mb={1:40,2:15,3:15,4:15,5:15,6:15}[w]; ix=[]; sg=[]; dm=[]
    while len(ix)<L+7:
        k=7*max(1,int(round(g.exponential(mb)/7))); wd=len(ix)%7; s=int(g.integers(a0,N-k)); s+=(wd-DAYS[s].weekday())%7; s=min(s,N-k-7) ; s+=(wd-DAYS[s].weekday())%7; r=np.arange(s,s+k); ix+=list(r); sg+=[1. if w==1 or g.random()<.5 else -1.]*k; dm+=[0. if w==1 else mu]*k
    ix=np.array(ix[:L]); sg=np.array(sg[:L]); dm=np.array(dm[:L]); x=X[ix].copy(); u=U[ix].copy()
    if w>1:
        x=(x-dm[:,None]/4)*sg[:,None]; u=np.maximum(u,np.maximum(x,0)); d=np.zeros(L); v2=x.sum(1).var()/2
        if w in(2,3,6):                                    # spells; w 3 weaker, w 6 short and choppy
            t=0; sz={2:.0070,3:.0035,6:.0070}[w]; ln={2:90,3:90,6:25}[w]; pr={2:(.45,.25,.30),3:(.45,.25,.30),6:(.4,.2,.4)}[w]
            while t<L: n=int(g.exponential(ln))+5; d[t:t+n]=g.choice([1.,0.,-1.],p=pr)*sz; t+=n
        elif w==4: d[:]=.025/365-v2                         # no edge: expected return = bills
        elif w==5:                                          # deep fall in the warm-up, then a long recovery, then a flat stretch
            q=int(g.integers(200,350)); d[:WU-q]=.001; d[WU-q:WU]=np.log(g.uniform(.25,.5))/q; r=int(g.integers(200,500)); d[WU:WU+r]=np.log(g.uniform(1.8,3.5))/r
        x+=d[:,None]/4
    p=np.exp(np.r_[0,np.cumsum(x)]); hi=np.maximum(p[:-1]*np.exp(u.ravel()),np.maximum(p[1:],p[:-1])); s=int(g.integers(0,N-L)); ir=M0['ir'][s:s+L]
    op=OPN[ix].copy(); op[0]=True; gd=np.zeros(L); t=0
    while t<L: n=int(g.exponential(150))+20; gd[t:t+n]=g.choice([.0008,0,-.0004],p=[.4,.3,.3]); t+=n
    gr=np.where(op,(GR[ix]-mg)*np.where(sg>0,1,-1)+gd,0.); gl=np.exp(np.cumsum(gr)); i=np.flatnonzero(op); q=np.log(p[::4]); m=q[:-1]-np.r_[np.zeros(30),q[:-1][:-30]]; m[:30]=0; z=np.zeros(L); e=g.standard_normal(L)
    for t in range(1,L): z[t]=.97*z[t-1]+(1-.97**2)**.5*e[t]
    return dict(p=p,hi=hi,gs=i,gp=gl[i],ir=ir,fund=A_+B_*m+NSD*z-cheap,kd=ir.copy())
W={1:'real blocks, own drift',2:'flips + strong spells',3:'flips + weak spells',4:'no edge',5:'deep fall, recovery',6:'choppy spells 25 d'}
V={'E1':dict(z=.5),'N2':dict(ma=False),'OP':dict(op=True),'S30':dict(S=.30),'2':dict(ma=False,now=False)}
def job(a):
    w,s=a; M=make(w,s); f=M['ir'][WU:]; q=lambda r:r[WU:]; b=q(run(M)[0]); b0=q(run(M,mult=0.)[0]); o={'w':w,'ret6':cagr(b),'fall6':fall(b),'fund':100*M['fund'][WU:].mean(),'bills':100*f.mean()*365}
    P=M['p'][::4]; r=np.diff(np.log(P)); m=np.r_[np.zeros(30),(P[30:-1]>P[:-31])]; y=q(m*(np.exp(r)-1-M['ir'])); o['sh30']=y.mean()/y.std()*365**.5; o['btc']=100*np.log(P[-1]/P[WU])/3
    for k,v in V.items():
        x,c,cl,t=run(M,**v); o[k]=equal(q(x),b,f)
        if k=='OP': o['closed']=cl
    o['E1 nocost']=equal(q(run(M,z=.5,mult=0.)[0]),b0,f); o['E1 fall']=fall(q(run(M,z=.5)[0]))-o['fall6']; o['N2 fall']=fall(q(run(M,ma=False)[0]))-o['fall6']
    av=(M['fund'][WU:]).mean(); F2=M['fund']-av+.03; M2={k:v for k,v in M.items()}; M2['_c']=M['_c']; bb=q(run(M,fund=F2)[0]); o['OP mean3%']=equal(q(run(M,op=True,fund=F2)[0]),bb,f); F3=F2-.02; o['OP mean1%']=equal(q(run(M,op=True,fund=F3)[0]),q(run(M,fund=F3)[0]),f)
    return o
if __name__=='__main__':
    n=int(sys.argv[1]); y=M0['p'][::4]; r=np.diff(y)/y[:-1]; m=np.r_[np.zeros(30),y[30:-1]>y[:-31]]; e=(m*(r-M0['ir']))
    for s in('2016-01-01','2020-01-01'): k=DAYS>=s; print('real 30-day trend Sharpe since',s,round(e[k].mean()/e[k].std()*365**.5,2))
    print('funding fit a,b,noise',A_,B_,NSD)
    with Pool(2) as P_: D=pd.DataFrame(P_.map(job,[(w,s) for w in W for s in range(n)],chunksize=20))
    D.to_csv('synth.csv',index=False,float_format='%.4g'); G=D.groupby('w'); T=G.mean(); T.index=[W[i] for i in T.index]; pd.set_option('display.width',250,'display.max_columns',40); print(T.round(2).T.to_string()); E=G.sem(); E.index=T.index; print('errors'); print(E.round(2).T.to_string())
