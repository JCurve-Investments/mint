"""Part 1. Calls in place of the coin. Day i runs from opening i to opening i+1 (gold: close to close); the wanted share u[i] is decided at price S[i]."""
from lib import *; import sys
from numba import njit
sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
YR=dict(btc=365.,gold=252.)
def surface(a):
    X=base(a); 
    if a=='gold':
        g=fred('GVZCLS')/100; X=X[X.index>=g.index[0]]; g=g.reindex(X.index).ffill(); A=.95*g; L=A.rolling(252,min_periods=60).mean().fillna(A); X['a30']=A; X['c30']=A+.01; X['p30']=A+.01; X['a90']=(A+L)/2; X['c90']=X.a90+.005; X['p90']=X.a90+.005; X['carry']=X.tb*252
    else:
        O=pd.read_csv(HERE+'btc_iv.csv',index_col=0,parse_dates=True); dv=pd.read_csv(R+'dvol.csv'); dv.index=pd.to_datetime(dv.t,unit='ms')+pd.Timedelta(days=1); dv=dv.c/100
        Q=pd.DataFrame(index=X.index); Q['dv']=dv.reindex(X.index)
        for T in('30','90'):
            o=O['atm'+T].dropna(); rat=(o/dv.reindex(o.index)).dropna().rolling(5,min_periods=1).median().reindex(X.index).ffill(); d=o.reindex(X.index).ffill(limit=12); X['a'+T]=(Q.dv*rat).fillna(d); X['a'+T]=X['a'+T].fillna(X['a30'])
            sk=lambda c: (O[c]-O['atm'+T]).dropna().rolling(9,min_periods=3).median().clip(-.15,.25).reindex(X.index).ffill().fillna(0)
            X['c'+T]=X['a'+T]+sk('c110'+T); X['p'+T]=X['a'+T]+sk('p90'+T)
        b=O.basis30.dropna().rolling(5,min_periods=1).median().clip(-.15,.3).reindex(X.index).ffill(); X['carry']=b.fillna(0)
        X=X[X.index>=O.atm30.dropna().index[0]]; X=X[X.a30.notna()]
    X['own']=ewv(base(a).close,YR[a]).reindex(X.index)
    import real; from spec import weights,PPD
    W=real.btc() if a=='btc' else real.gld(); w,V=weights(W); k=PPD[a]; u=pd.Series(w['E1'][::k],pd.DatetimeIndex(W['days'])[:len(w['E1'][::k])]); X['u']=u.reindex(X.index).fillna(0)
    X['ret']=X.close.shift(-1)/X.close-1; X=X[:-1]; X['day']=np.r_[(X.index[1:]-X.index[:-1]).days,1]; X['dv']=ewv(base(a).close,YR[a]).reindex(X.index).fillna(.6 if a=='btc' else .15)/YR[a]**.5
    return X
def smile(A,c,p,m,t,T0):
    """m=ln(K/S); straight line through -10%, 0, +10%, stretched with the time left"""
    z=np.clip(m*(T0/max(t,T0/6))**.5,-.2,.2); return A+(c-A)*z/.0953 if z>0 else A+(p-A)*(-z)/.1054
FEE=dict(btc=(.0008,.02),gold=(.0005,0.))
def twin(X,a,u=None):
    u=X.u.values if u is None else u; d=np.abs(np.diff(np.r_[0,u])); c=d*(FEE[a][0]+FEE[a][1]*X.dv.values); return u*(X.ret.values-X.tb.values)-c    # return above T-bills
def spells(X):
    u=X.u.values>.05; s=np.cumsum(np.r_[True,u[1:]!=u[:-1]]); return u,s
def run(X,a,form='F1',T=30,km=1.,sp=None,gap=None,mult=1.,ivadd=0.):
    """returns: r above T-bills, parts. sp: half-spread in volatility (fraction)"""
    sp=(.02 if a=='btc' else .01) if sp is None else sp; gap=(.35 if a=='btc' else .08) if gap is None else gap; Ts=str(T)
    S=X.close.values; u=X.u.values; tb=X.tb.values; A,C,Pp=[X[k+Ts].values+ivadd for k in 'acp']; car=X.carry.values; own=X.own.values; n=len(X); dd=X.day.values; feeA,feeB=FEE[a]; dv=X.dv.values; ret=X.ret.values; iv2=X['a'+Ts].values
    A=np.maximum(A,.03);C=np.maximum(C,.03);Pp=np.maximum(Pp,.03)
    r=np.zeros(n); prem=np.zeros(n); back=np.zeros(n); tcost=np.zeros(n); opt=np.zeros(n); cr=np.full(n,np.nan); hd=np.zeros(n); q=0.; K=t=0.; last=0.; ch=0.; age=0; coinblock=0; Se=np.r_[S,S[-1]*(1+ret[-1])]
    wing=.10 if a=='btc' else .04
    def val(j,s,K,t,k=1.):
        if form=='F5':
            F=s*(1+car[j]*t); o=[]
            for Q in(K,K*(1-wing)): v=smile(A[j],C[j],Pp[j],np.log(Q/s),t,T/365)*k; o.append(bs(F,Q,v,t,'P'))
            return (o[1]-o[0])*np.exp(-tb[j]*YR[a]*t),smile(A[j],C[j],Pp[j],np.log(K/s),t,T/365),F
        F=s*(1+car[j]*t); m=np.log(K/s); v=smile(A[j],C[j],Pp[j],m,t,T/365)*k; return bs(F,K,v,t)*np.exp(-tb[j]*YR[a]*t),v,F
    for i in range(n):
        on=u[i]>.05; age=age+1 if on else 0; want=u[i] if on else 0.
        share=dict(F1=1.,F2=.5,F3=1. if age<=20 else 0.,F4=1.,F5=1.)[form]
        if form=='F5': share=1. if age<=20 else 0.
        if form=='F4':
            if not on: coinblock=0
            elif q==0 and coinblock==0 or (q>0 and t*365<=2.01) or age==1:
                if iv2[i]<own[i]: coinblock=0
                else: coinblock=T-2
            if coinblock>0: share=0.; coinblock=max(0,coinblock-dd[i])
        wo=want*share; wc=want-wo
        c=abs(wc-ch)*(feeA+feeB*dv[i]); ch=wc
        # close or roll
        if q>0 and (wo==0 or t*365<=2.01 or abs(wo-last)>.1):
            V,v,F=val(i,S[i],K,t); x=q*((sp*(vega(F,K,v,t)+(vega(F,K*(1-wing),v,t) if form=='F5' else 0)))+.0003*S[i]*(2 if form=='F5' else 1)); x=min(x,q*V) if form!='F5' else x; c+=x; tcost[i]+=x; back[i]+=q*V; q=0.
        if q==0 and wo>0: t=T/365; K=S[i]*km; V,v,F=val(i,S[i],K,t); q=wo/S[i]; x=q*((sp*(vega(F,K,v,t)+(vega(F,K*(1-wing),v,t) if form=='F5' else 0)))+.0003*S[i]*(2 if form=='F5' else 1)); c+=x; tcost[i]+=x; prem[i]+=q*V; last=wo
        p=0.
        if q>0:
            V0,_,_=val(i,S[i],K,t); t2=max(t-dd[i]/365,0); j=min(i+1,n-1); V1=val(j,Se[i+1],K,t2)[0] if t2>0 else (max(Se[i+1]-K,0) if form!='F5' else max(K*(1-wing)-Se[i+1],0)-max(K-Se[i+1],0)); p=q*(V1-V0-V0*tb[i]); t=t2; opt[i]=p; F0=S[i]*(1+car[i]*t); hh=.001; dl=(val(i,S[i]*(1+hh),K,t+dd[i]/365 if t2>0 else 1e-4+dd[i]/365)[0]-val(i,S[i]*(1-hh),K,t+dd[i]/365 if t2>0 else 1e-4+dd[i]/365)[0])/(2*hh*S[i]); hd[i]=p-q*dl*S[i]*(ret[i]-tb[i]); cr[i]=q*(val(i,S[i]*(1-gap),K,max(t,1e-4),1.5)[0]-V0)-ch*gap
        elif on: cr[i]=-ch*gap
        r[i]=p+ch*(ret[i]-tb[i])-c; q=q/(1+tb[i]+r[i])
    return r,dict(prem=prem,back=back,cost=tcost,opt=opt,crash=cr,hedged=hd)
@njit(cache=True)
def falls(x,ix,L,H):
    o=np.empty(ix.shape[0])
    for b in range(ix.shape[0]):
        e=1.;m=1.;f=0.;t=0
        for s in ix[b]:
            for j in range(L):
                if t>=H: break
                e*=1+max(x[s+j],-.99); t+=1
                if e>m: m=e
                elif 1-e/m>f: f=1-e/m
        o[b]=f
    return o
def judge(X,a,r0,r1,B=2000,seed=1):
    y=YR[a]; tb=X.tb.values; L=91 if a=='btc' else 63; H=int(10*y); g=np.random.default_rng(seed); ix=g.integers(0,len(r0)-L,(B,H//L+1)); tf=lambda r:100*np.median(falls(r+tb,ix,L,H)); G=lambda r:growth(r+tb,y); k=r0.std()/r1.std(); o=dict(k=k)
    f0=tf(r0); o['base_growth']=G(r0); o['base_typfall']=f0; o['base_fall']=fall(r0+tb); o['raw_growth']=G(r1); o['raw_typfall']=tf(r1); o['raw_swing']=100*r1.std()*y**.5; o['base_swing']=100*r0.std()*y**.5
    n=len(r0)//L; bl=lambda d:float(np.std([np.mean(d[g.integers(0,n,n)]) for _ in range(2000)]))
    def cmp(k): d=(np.log1p(np.maximum(k*r1+tb,-.99))-np.log1p(r0+tb)); d=d[-n*L:].reshape(n,L).mean(1)*y*100; return float(np.mean(np.log1p(np.maximum(k*r1+tb,-.99))-np.log1p(r0+tb))*y*100),bl(d)
    o['swing_gain'],o['swing_se']=cmp(k); o['swing_typfall']=tf(k*r1); o['swing_fall']=fall(k*r1+tb)
    def sol(f,t,lo=.02,hi=6.): 
        for _ in range(22): m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<t else (lo,m)
        return (lo+hi)/2
    kf=sol(lambda k:tf(k*r1),f0); o['tf_k']=kf; o['tf_gain'],o['tf_se']=cmp(kf); kw=sol(lambda k:fall(k*r1+tb),o['base_fall']); o['wf_k']=kw; o['wf_gain'],o['wf_se']=cmp(kw)
    ks=np.linspace(.05,5,60); gs=np.array([G(k*r1) for k in ks]); hit=np.flatnonzero(gs>=o['base_growth']); 
    if len(hit): kg=ks[hit[0]]; o['ret_k']=kg; o['ret_typfall']=tf(kg*r1)
    else: o['ret_k']=o['ret_typfall']=np.nan
    u,s=spells(X); D=pd.DataFrame(dict(s=s,u=u,a=r0,b=r1*k)); g2=D[D.u].groupby('s')[['a','b']].sum(); bad=g2.a<0; top=g2.a.nlargest(10).index
    o['false_base']=100*g2.a[bad].sum()/len(r0)*y; o['false_new']=100*g2.b[bad].sum()/len(r0)*y; o['false_cut']=1-o['false_new']/o['false_base']; o['top10_kept']=g2.b[top].sum()/g2.a[top].sum(); o['spells']=len(g2); o['false_n']=int(bad.sum()); d=100*k*r1-100*r0
    return o
if __name__=='__main__':
    a=sys.argv[1]; X=surface(a); r0=twin(X,a); y=YR[a]; print(a,X.index[0],X.index[-1],len(X),'daily twin against the half as frozen: growth',round(growth(r0+X.tb,y),2),round(growth(X.e1,y),2),'swing',round(r0.std()*y**.5*100,1),round((X.e1-X.tb).std()*y**.5*100,1)); rows=[]
    def go(nm,**k): 
        r1,p=run(X,a,**k); o=judge(X,a,r0,r1,B=1000); ys=len(X)/y; on=X.u.values>.05; o.update(name=nm,premium_yr=100*p['prem'].sum()/ys,back_yr=100*p['back'].sum()/ys,cost_yr=100*p['cost'].sum()/ys,crash_new=100*np.nanmean(p['crash'])*o['k'],crash_worst=100*np.nanmin(p['crash'])*o['k'],crash_base=-100*(X.u.values[on].mean())*(.35 if a=='btc' else .08),vol_paid=100*p['hedged'].sum()/ys,raw_loss_vs_coin=100*(r1.sum()-r0.sum())/ys); rows.append(o); return r1
    KEEP={}
    for F in('F1','F2','F3','F4','F5'): KEEP[F]=go(F+' 30d at price',form=F)
    for nm,z in(('W5 half coin 20d',.5),('W0 wait 20d',0.)):
        on=X.u.values>.05; ag=np.zeros(len(X)); 
        for i in range(len(X)): ag[i]=(ag[i-1] if i else 0)+1 if on[i] else 0
        uu=np.where(ag<=20,z,1.)*X.u.values; r1=twin(X,a,uu); o=judge(X,a,r0,r1,B=1000); o.update(name=nm,crash_new=-100*uu[on].mean()*(.35 if a=='btc' else .08)*o['k']); rows.append(o); KEEP[nm[:2]]=r1
    for F in('F1','F2','F3','F4','F5'):
        for T,km in((30,1.1),(90,1.),(90,1.1)) if F!='F5' else (): go(f'{F} {T}d x{km}',form=F,T=T,km=km)
        for s in((.005,.015,.03) if a=='btc' else (.005,.015)): go(f'{F} 30d spread {s}',form=F,sp=s)
        go(f'{F} 30d spread 0',form=F,sp=0.)
    D=pd.DataFrame(rows).set_index('name'); D.to_csv(HERE+f'out_trend_{a}.csv'); pd.DataFrame(KEEP|dict(base=r0,tb=X.tb.values),index=X.index).to_csv(HERE+f'out_trend_{a}_daily.csv')
    pd.set_option('display.width',250); print(D[['k','raw_growth','raw_swing','swing_gain','swing_se','tf_gain','tf_se','wf_gain','ret_typfall','false_cut','top10_kept','crash_new','crash_worst','premium_yr','back_yr','cost_yr','vol_paid','raw_loss_vs_coin']].round(2).to_string()); D=D; from scipy.stats import t as Tt
    d5=KEEP['F5']; w5=KEEP['W5']; k5=r0.std()/d5.std(); kw=r0.std()/w5.std(); z=(np.log1p(k5*d5+X.tb.values)-np.log1p(kw*w5+X.tb.values)); L=91 if a=='btc' else 63; n=len(z)//L; b=z[-n*L:].reshape(n,L).mean(1)*y*100; print('F5 against W5 at equal swing: %.2f (%.2f)'%(z.mean()*y*100,b.std(ddof=1)/n**.5)); d3=KEEP['F3']; z=np.log1p(d3*r0.std()/d3.std()+X.tb.values)-np.log1p(kw*w5+X.tb.values); b=z[-n*L:].reshape(n,L).mean(1)*y*100; print('F3 against W5: %.2f (%.2f)'%(z.mean()*y*100,b.std(ddof=1)/n**.5))
    print({k:round(float(D.iloc[0][k]),2) for k in('base_growth','base_swing','base_typfall','base_fall','false_base','spells','false_n','crash_base')})
