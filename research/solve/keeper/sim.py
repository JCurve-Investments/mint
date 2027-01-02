"""Step 2, built from SPEC.md. Run from /tmp: python3 .../sim.py main|extra|record"""
import sys,numpy as np,pandas as pd; from numba import njit,prange
K='/home/user/mint/research/solve/keeper/'; R='/home/user/mint/research/'; T=3652; TB=.04/365
rd=lambda f:pd.read_csv(f,index_col=0,parse_dates=True)
f=rd(K+'fund_daily.csv').dropna(); ix=f.index; b=rd(R+'bottle2/base_btc.csv').reindex(ix); g=rd(R+'bottle2/base_gold.csv'); g=g[g.index<'2025-07-01']
XB=(f.e1-f.tb).values.copy(); XF=(f.fund-f.tb).values.copy(); HB=b.held.values.copy(); HF=f.held.values.copy(); XG=(g.e1-g.tb).reindex(ix).fillna(0).values.copy(); HG=g.held.reindex(g.index.union(ix)).ffill().reindex(ix).values.copy(); n=len(ix)
@njit(parallel=True)
def life(I,E,C,lev,Y,Hc,G,hg,s,cf,A,harsh):
    """Y excess a day of the Bitcoin half, Hc its holding, G gold. A: loss table: 0 ex1, 1 ex2, 2 coin keepers on, 3 coins-only flag, 4 share of the broker not covered"""
    N,T=I.shape; out=np.empty((N,3))
    for k in prange(N):
        w=0.; pk=0.; dd=0.; y0=0.; los=0
        for t in range(T):
            i=I[k,t]; e=E[k,t]; r=TB+s*(.5*(Y[i]+lev[k]*HB[i])+.5*G[i])-cf/36500
            if C[k,t]: r-=.35*.5*s*Hc[i]
            if e:
                l=0.
                if e&1: l+=s*(A[0]*HB[i] if A[3] else A[0])
                if e&2: l+=s*A[1]
                if harsh:
                    if e&4 and A[2]: l+=.5*s*Hc[i]
                    if e&32: l+=.5*s*hg[i]
                    if e&16: l+=.5*(1-A[4]*s)
                else:
                    if e&4 and A[2]: l+=.25*s*Hc[i]
                    if e&8 and A[2]: l+=.25*s*Hc[i]
                    if e&32: l+=.25*s*hg[i]
                    if e&64: l+=.25*s*hg[i]
                    if e&16: l+=.1*(1-A[4]*s)
                r=(1+r)*(1-min(l,.99))-1
            w+=np.log1p(r)
            if w>pk: pk=w
            if pk-w>dd: dd=pk-w
            if (t+1)%365==0 and t<3650: los+=(w<y0); y0=w
        out[k,0]=w; out[k,1]=1-np.exp(-dd); out[k,2]=los/10
    return out
def draws(seed,N,world,ex=.019,harsh=False):
    r=np.random.default_rng([seed,7]); q=1/60 if world=='A' else 1/182; I=np.empty((N,T),np.int32); cur=r.integers(0,n,N)
    for t in range(T): j=r.random(N)<q; cur=np.where(j,r.integers(0,n,N),(cur+1)%n); I[:,t]=cur
    z=r.standard_normal(N)*(.116/HB.mean()/365 if world=='B' else 0.); C=(r.random((N,T),np.float32)<.05/365) if world=='B' else np.zeros((N,T),bool)
    E=np.zeros((N,T),np.uint8); rt=[ex,ex]+([.01,0,.005,.01,0] if harsh else [.005,.005,.001,.005,.005])
    for c,p in enumerate(rt): E|=((r.random((N,T))<p/365).astype(np.uint8)<<c)
    return I,E,C,z
def stat(o): return np.array([100*np.expm1(np.median(o[:,0])/T*365),100*np.median(o[:,1]),100*np.quantile(o[:,1],.95),100*o[:,2].mean()])
def bis(fn,lo,hi,it=14):
    for _ in range(it): m=(lo+hi)/2; lo,hi=(m,hi) if fn(m) else(lo,m)
    return (lo+hi)/2
NO=np.zeros(5)
FORM=lambda nm,f=1.:{'one':np.array([.5*f,0,0,0,.5]),'coins only':np.array([.5,0,0,1,.5]),'two':np.array([.25*f,.25*f,0,0,.5]),'funds':np.array([0,0,1,0,0.])}[nm]
class W:
    def __init__(s,world,plan,N=8000):
        s.world=world; s.plan=plan; eg=(np.log(1.06)-.04)/365; s.G=XG-(XG.mean()-eg)/HG.mean()*HG; D=draws(999,N,world); z0=np.zeros_like(D[1])
        s.kb=bis(lambda k:stat(life(D[0],z0,D[2],D[3],XB-k*HB,HB,s.G,HG,1.,0.,NO,False))[0]>100*plan,-.002,.01,18); s.YB=XB-s.kb*HB
    def go(s,D,form,size,cv=0.,cf=0.,f=1.,harsh=False):
        if form=='funds': Y=XF-(XF.mean()-s.YB.mean()+2*cv/36500)/HF.mean()*HF; H=HF
        else: Y=s.YB-(2*cv/36500)/HB.mean()*HB; H=HB
        return stat(life(D[0],D[1],D[2],D[3],Y,H,s.G,HG,size,cf,FORM(form,f),harsh))
    def match(s,D,form,target,lo,hi,**k):
        z=bis(lambda q:s.go(D,form,q,**k)[0]<target,lo,hi); return z,s.go(D,form,z,**k)
    def even(s,D,B,s0,**k):
        return bis(lambda c:s.match(D,'funds',B[0],.3*s0,1.9*s0,cv=c,**k)[1][1]<.9*B[1],-2,4,10)
COST={'planned $50,000':(.17,.20),'$10,000, $1':(.17,1.01),'no commission':(.17,0.),'low':(-.17,0.),'high':(.88,.20)}
def cell(world,plan,s0=1.,base='one',f=1.,ex=.019,harsh=False,forms=None,seeds=(1,2,3,4),N=8000,even=True,say=True):
    w=W(world,plan); forms=forms or {**{k:('funds',)+v for k,v in COST.items()},'two exchanges':('two',.05,0.)}; Q={}
    for sd in seeds:
        D=draws(sd,N,world,ex,harsh); B=w.go(D,base,s0,f=f,harsh=harsh); nof=stat(life(D[0],np.zeros_like(D[1]),D[2],D[3],w.YB,HB,w.G,HG,s0,0.,NO,False)); Q.setdefault('no failures',[]).append(np.r_[nof,s0,0,0,0]); Q.setdefault('BASE',[]).append(np.r_[B,s0,0,0,0])
        for k,(fm,cv,cf) in forms.items():
            z,q=w.match(D,fm,B[0],.3*s0,1.9*s0,cv=cv,cf=cf,f=f,harsh=harsh); Q.setdefault(k,[]).append(np.r_[q,z,100*(q[1]/B[1]-1),q[3]-B[3],100*(q[2]/B[2]-1)])
        if even: Q.setdefault('break-even',[]).append(np.full(8,w.even(D,B,s0,f=f,harsh=harsh)))
    rows=[]
    for k,v in Q.items():
        m,e=np.mean(v,0),np.std(v,0,ddof=1)/len(v)**.5; rows.append([world,plan,s0,base,f,ex,harsh,k,*m,e[5],e[6],e[0],e[7]])
        if say: print(f'{world} {plan:.0%} s{s0} {base} f{f} ex{ex} {"HARSH" if harsh else ""} {k:16s} '+(f'cv at the mark {m[0]:.2f} ({e[0]:.2f})' if k=='break-even' else f'return {m[0]:.2f} fall {m[1]:.1f} 1in20 {m[2]:.1f} losing {m[3]:.1f} size {m[4]:.3f} | fall {m[5]:+.1f}% ({e[5]:.1f}) losing {m[6]:+.1f} ({e[6]:.1f}) 1in20 {m[7]:+.0f}%'),flush=True)
    return rows
COL='world,plan,size0,base,lost,exchange_rate,harsh,form,return,fall,fall20,losing,size,fall_change,losing_change,fall20_change,se_fall_change,se_losing,se_return,se_fall20'.split(',')
if __name__=='__main__':
    A=[]; m=sys.argv[1]; PL=[float(sys.argv[2])] if len(sys.argv)>2 else [.14,.10]; tag='_'+sys.argv[2] if len(sys.argv)>2 else ''
    if m=='main': A+=cell('A',.14)+cell('A',.10)
    if m=='grid':
        for p in PL:
            A+=cell('A',p,f=.5); A+=cell('A',p,base='coins only'); A+=cell('A',p,s0=.5); A+=cell('A',p,s0=.5,f=.5)
    if m=='hard':
        for p in(.14,.10): A+=cell('A',p,harsh=True); A+=cell('B',p); A+=cell('B',p,f=.5)
    if m=='rest1': A+=cell('A',.14,s0=.5,f=.5); A+=cell('A',.10,s0=.5,f=.5); A+=cell('A',.10,ex=.01,f=.5,forms={k:('funds',)+COST[k] for k in('planned $50,000','no commission')})
    if m=='rest2': A+=cell('A',.10,harsh=True); A+=cell('B',.10); A+=cell('B',.10,f=.5)
    if m=='rest3': A+=cell('B',.10,f=.5)
    if m=='shape':                                   # after the seal: where the gap to d2.py comes from. Funds at cost 0 and .37
        for p in(.14,.10):
            for nm,own in(('fund days',1),('e1 days',0)):
                for kp in(1,0):
                    o=[]
                    for sd in(1,2):
                        if own: XF[:]=f.fund.values-f.tb.values; HF[:]=f.held.values
                        else: XF[:]=XB; HF[:]=HB
                        w=W('A',p); D=list(draws(sd,8000,'A')); B=w.go(D,'one',1.); D2=D[:]; D2[1]=D[1] if kp else D[1]&0
                        o.append([100*(w.match(D2,'funds',B[0],.3,1.9,cv=c)[1][1]/B[1]-1) for c in(0,.37)])
                    print(f'{p:.0%} {nm} keepers and broker {"on" if kp else "off"}: fall at cost 0 / .37:',np.mean(o,0).round(1),flush=True)
    if m=='rate':
        F={k:('funds',)+COST[k] for k in('planned $50,000','no commission')}
        for p in PL:
            for e in(.01,.005): A+=cell('A',p,ex=e,forms=F)
            A+=cell('A',p,ex=.01,f=.5,forms=F)
    if m=='record':
        S0=(XB.copy(),XF.copy(),XG.copy(),HB.copy(),HF.copy(),HG.copy()); rr=np.random.default_rng(55); F={'planned $50,000':('funds',)+COST['planned $50,000'],'high':('funds',)+COST['high']}; U=[]
        for k in range(20):
            st=rr.integers(0,n,n//91+1); i=((st[:,None]+np.arange(91))%n).ravel()[:n]
            for a,x in zip((XB,XF,XG,HB,HF,HG),S0): a[:]=x[i]
            for p in PL:
                q=cell('A',p,seeds=(1+k,),N=4000,forms=F,even=False,say=False) if False else None
                w=W('A',p,4000); D=draws(1+k,4000,'A'); B=w.go(D,'one',1.)
                for nm,(fm,cv,cf) in F.items(): z,x=w.match(D,fm,B[0],.3,1.9,cv=cv,cf=cf); U.append((k,p,nm,100*(x[1]/B[1]-1),x[3]-B[3],B[1],x[1]))
            print(k,U[-4:],flush=True)
        U=pd.DataFrame(U,columns='draw,plan,cost,fall,losing,base,funds'.split(',')); U.to_csv(K+'out_record.csv',index=False,float_format='%.3f'); print(U.groupby(['plan','cost'])[['fall','losing','base','funds']].agg(['mean','std']).round(2).to_string()); print(U.assign(met=U.fall<=-10).groupby(['plan','cost']).met.mean())
    if A: pd.DataFrame(A,columns=COL).to_csv(K+f'out_{m}{tag}.csv',index=False,float_format='%.3f')
