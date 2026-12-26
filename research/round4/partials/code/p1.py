"""Topic 1: rules that take profits out, against a constant size."""
from com import *
NM=['const','S','R','Y','H','F','T','K','G']; C={k:i for i,k in enumerate(NM)}
@njit(cache=True)
def sim(X,cash,rule,p,q,cost,N0,sw):
    """X[B,N] daily returns above T-bills of the full-size account. returns end wealth, worst fall, lowest wealth, average size, timing sum((k-mean k)x)"""
    B,N=X.shape; o=np.empty((B,6))
    for b in range(B):
        W=1.; pk=1.; f=0.; lo=1.; k=1.; pot=0.; sk=0.; skx=0.; sx=0.; ys=1.; done=False; last=1.; pr=1/(.046**2); mu=.111; pm=pr*mu; pw=pr; ref=False
        if rule==0: k=p
        elif rule==5: k=min(1.,p*(1-np.exp(-cash*N0)))
        elif rule==6: k=min(1.,p*q)
        elif rule==7: k=.6
        for i in range(N):
            x=X[b,i]; W0=W; W*=1+cash+k*x; kd=k*(1+cash+x)/(1+cash+k*x); sk+=k; skx+=k*x; sx+=x
            kn=kd
            if rule==0: kn=p
            elif rule==1 or rule==2:
                if W>pk: kn=max(0.,kd-p*(W-pk)/W); ref=False
                if rule==2 and W<=.9*pk and not ref: kn=1.; ref=True
            elif rule==3:
                if (i+1)%365==0:
                    if W>ys: kn=max(0.,kd-p*(W-ys)/W)
                    ys=W
            elif rule==4:
                if W>=2 and not done: kn=max(0.,kd-1/W); done=True
            elif rule==5: kn=max(0.,min(1.,p*(1-np.exp(-cash*(N0-1-i))/W)))
            elif rule==6: kn=max(0.,min(1.,p*(1-(1-q)*max(pk,W)/W)))
            elif rule==7:
                pw+=1/(365*sw*sw); pm+=x/(sw*sw); kn=k if (i+1)%30 else max(0.,min(1.,.6*(pm/pw)/.111))
            elif rule==8:
                if W>=2: done=True
                kn=1/3. if done else 1.
            W-=cost*abs(kn-kd)*W; k=kn; pk=max(pk,W); f=max(f,1-W/pk); lo=min(lo,W)
        o[b,0]=W; o[b,1]=f; o[b,2]=lo; o[b,3]=sk/N; o[b,4]=(skx-sk/N*sx)*365/N; o[b,5]=k
    return o
RULES=dict(S25=(1,.25,0),S50=(1,.5,0),S100=(1,1.,0),Y50=(3,.5,0),H=(4,0,0),R50=(2,.5,0),F3=(5,3.,0),F5=(5,5.,0),T10x3=(6,3.,.10),T10x6=(6,6.,.10),T15x3=(6,3.,.15),T15x6=(6,6.,.15),K=(7,0,0),G=(8,0,0))
KG=np.round(np.arange(.02,1.0001,.02),2)
def stats(o): W,f,lo=o[:,0],o[:,1],o[:,2]; return np.array([np.median(W),np.quantile(W,.05),np.quantile(W,.95),100*np.mean(W<1),100*np.mean(lo<.9),100*np.mean(f>.10),100*np.median(f),100*np.quantile(f,.95),o[:,3].mean(),100*np.mean(f>.20),W.mean()])
SN=['mid_wealth','w5','w95','p_end_below_start','p_ever_10_under_start','p_fall_over_10','mid_fall','bad_fall','avg_size','p_fall_over_20','mean_wealth']
def compare(X,cash,rules=RULES,groups=20,cost=.001,sw=.142):
    B,N=X.shape; cs=[sim(X,cash,0,k,0.,cost,N,sw) for k in KG]; g=np.arange(B)%groups; CS=np.array([stats(o) for o in cs]); CG=np.array([[stats(o[g==j]) for o in cs] for j in range(groups)]); R={}
    def at(S,col,v): i=np.interp(v,S[:,col],np.arange(len(S))); return np.array([np.interp(i,np.arange(len(S)),S[:,c]) for c in range(S.shape[1])]),float(np.interp(i,np.arange(len(S)),KG))
    for n,(r,p,q) in rules.items():
        o=sim(X,cash,r,float(p),float(q),cost,N,sw); s=stats(o); SG=[stats(o[g==j]) for j in range(groups)]; R[n]=dict(rule=dict(zip(SN,s)),timing=100*o[:,4].mean())
        for nm,col in(('same_avg_size',8),('same_mid_fall',6),('same_bad_fall',7),('same_fall10',5)):
            m,kk=at(CS,col,s[col]); d=[SG[j]-at(CG[j],col,SG[j][col])[0] for j in range(groups)]; R[n][nm]=dict(size=kk,diff=dict(zip(SN,s-m)),se=dict(zip(SN,np.std(d,0,ddof=1)/groups**.5)),const=dict(zip(SN,m)))
    return R,{f'{k:g}':dict(zip(SN,s)) for k,s in zip(KG,CS)}
def show_(R,yrs):
    a=lambda w:100*(w**(1/yrs)-1); rows=[]
    for n,v in R.items():
        s=v['rule']; m=v['same_mid_fall']; b=v['same_bad_fall']; e=v['same_avg_size']; rows.append(dict(rule=n,ret=a(s['mid_wealth']),lo=a(s['w5']),hi=a(s['w95']),end_below=s['p_end_below_start'],ever10=s['p_ever_10_under_start'],f10=s['p_fall_over_10'],fall=s['mid_fall'],bad=s['bad_fall'],size=s['avg_size'],timing=v['timing'],A_ret=a(s['mid_wealth'])-a(e['const']['mid_wealth']),A_fall=e['diff']['mid_fall'],A_bad=e['diff']['bad_fall'],M_k=m['size'],M_ret=a(s['mid_wealth'])-a(m['const']['mid_wealth']),M_se=100*m['se']['mid_wealth']/s['mid_wealth']/yrs,M_bad=m['diff']['bad_fall'],M_end=m['diff']['p_end_below_start'],M_f20=m['diff']['p_fall_over_20'],B_ret=a(s['mid_wealth'])-a(b['const']['mid_wealth']),B_se=100*b['se']['mid_wealth']/s['mid_wealth']/yrs,B_end=b['diff']['p_end_below_start']))
    return pd.DataFrame(rows).set_index('rule')
if __name__=="__main__":
    pd.set_option('display.width',250,'display.max_columns',40); O={}; M=real(); r=account(M,mint(M)); c=rf(M); ex=(r-c).values; CASH=.026/365; n=len(ex); sw=ex.std()*365**.5; print('days',n,'swing',sw)
    B,N=6000,3650; g=np.random.default_rng(4); J=((g.integers(0,n,(B,N//91+1))[...,None]+np.arange(91))%n).reshape(B,-1)[:,:N]; lv=np.log1p(np.maximum(g.normal(14,4.6,B),-50)/100)/365+sw*sw/2/365-CASH; w_=mint(M); q=pd.Series(np.nan_to_num(np.hypot(.5*w_['wb'][::4]*btc_vol(M)[::4],.5*np.r_[0,w_['wg'][:-1]]*gold_vol(M))),M.days)[START:].values; q=q/q.mean(); base=ex-ex.mean()*q; Q=q[J]
    X=base[J]+lv[:,None]*Q
    def go(nm,X,**k):
        R,Cn=compare(X,CASH,**k); T=show_(R,X.shape[1]/365); O[nm]=dict(rules=R,constants={q:Cn[q] for q in('0.1','0.2','0.3','0.4','0.5','0.6','0.8','1')}); T.to_csv(OUT+f'p1_{nm}.csv',float_format='%.2f'); print('\n==',nm); print(T.round(1).to_string()); f=Cn['1']; print('full size: return %.1f, fall %.1f'%(100*(f['mid_wealth']**(365/X.shape[1])-1),f['mid_fall'])); return R,Cn
    R,Cn=go('planning',X)
    for q in('0.1','0.2','0.3','0.4','0.6','0.8','1'): v=Cn[q]; print(q,'ret %.1f (%.1f %.1f) end below %.1f ever10 %.1f fall>10 %.1f fall %.1f bad %.1f'%tuple([100*(v[k]**.1-1) for k in('mid_wealth','w5','w95')]+[v[k] for k in('p_end_below_start','p_ever_10_under_start','p_fall_over_10','mid_fall','bad_fall')]))
    # worlds
    g=np.random.default_rng(5); B2=3000; Xi=g.standard_normal((B2,N))*sw/365**.5+lv[:B2,None]; go('independent',Xi)
    d=(g.exponential(20,B2)*365).astype(int); Xd=X[:B2]-np.where(np.arange(N)>=d[:,None],lv[:B2,None],0.)*Q[:B2]; g2=np.random.default_rng(8); Xj=X[:B2].copy(); Xj[g2.random(Xj.shape)<.01/365]-=.21; go('with_bitcoin_halving_days',Xj); go('income_dies',Xd)
    @njit
    def plant(Z,mu,amp,Q):
        """reward higher (amp>0) or lower (amp<0) while the full-size account is over 5% under its high"""
        B,N=Z.shape; X=Z.copy()
        for b in range(B):
            e=pk=0.
            for i in range(N): u=pk-e>.05; X[b,i]=Z[b,i]+(mu[b]+(amp if u else -amp))*Q[b,i]; e+=X[b,i]; pk=max(pk,e)
        return X
    go('rebound_planted',plant(base[J][:B2],lv[:B2],.10/365,Q[:B2])); go('trending_planted',plant(base[J][:B2],lv[:B2],-.10/365,Q[:B2]))
    # real history
    rows=[]; Rr=sim(ex[None],float(c.mean()),0,1.,0.,.001,n,sw)
    KF=np.round(np.arange(.02,1.0001,.01),2); cr=np.array([sim(ex[None],float(c.mean()),0,k,0.,.001,n,sw)[0] for k in KF]); jb=boot(n,1000); XB=ex[jb]; m2=XB.shape[1]; cb=np.array([sim(XB,float(c.mean()),0,k,0.,.001,m2,sw) for k in KF[::4]])
    y=lambda w,n=n:100*(w**(365/n)-1)
    for nm,(ru,p,q) in RULES.items():
        o=sim(ex[None],float(c.mean()),ru,float(p),float(q),.001,n,sw)[0]; kf=np.interp(o[1],cr[:,1],KF); ka=o[3]; w=lambda k:np.interp(k,KF,cr[:,0]); ob=sim(XB,float(c.mean()),ru,float(p),float(q),.001,m2,sw); d=[]
        for b in range(XB.shape[0]): kk=np.interp(ob[b,1],cb[:,b,1],KF[::4]); d.append(y(ob[b,0],m2)-y(np.interp(kk,KF[::4],cb[:,b,0]),m2))
        rows.append(dict(rule=nm,ret=y(o[0]),fall=100*o[1],avg_size=ka,end_size=o[5],timing=100*o[4],ret_const_same_size=y(w(ka)),fall_const_same_size=100*np.interp(ka,KF,cr[:,1]),size_same_fall=kf,ret_const_same_fall=y(w(kf)),gain_same_fall=y(o[0])-y(w(kf)),gain_middle=np.median(d),gain_se=np.std(d),lo=np.quantile(d,.05),hi=np.quantile(d,.95)))
    T=pd.DataFrame(rows).set_index('rule'); T.to_csv(OUT+'p1_real.csv',float_format='%.2f'); print('\n== real'); print(T.round(1).to_string()); O['real']=T.to_dict('index'); save('p1',O)
