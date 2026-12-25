"""Part 3: frontier."""
from base2 import *; O={}; D=TB.index; base=K.ledger(M3,m2['wb'],m2['wg'],'best').total.reindex(D); n=len(D); t=TB.values; bill=t.mean()*365
xt=(base-TB).values; sT=xt.std()*365**.5; k_,r_,c_=level(xK,.5).values/.10,level(xR,.5).values,level(xC,3.).values                  # per dollar
@njit(cache=True)
def paths(ix,z,add):
    """z: daily returns of one mix, add: extra per history; returns growth a year and worst fall at closes for two horizons"""
    B,N=ix.shape; o=np.empty((B,4))
    for b in range(B):
        e=0.; pk=0.; f=0.
        for i in range(N):
            e+=np.log1p(z[ix[b,i]]+add[b]); pk=max(pk,e); f=max(f,pk-e)
            if i==2007: o[b,0]=100*(np.exp(e*365/2008)-1); o[b,1]=100*(1-np.exp(-f))
        o[b,2]=100*(np.exp(e*365/N)-1); o[b,3]=100*(1-np.exp(-f))
    return o
def book(w,c,re,s): return t+w*xt+c*k_+re*r_+s*c_
def draws(B,seed=8,mid=14.,sd=4.6): g=np.random.default_rng(seed); return g.normal(mid,sd,B),g.uniform(0,1,B)-.5,g.uniform(0,1,B)-.5,g.uniform(0,6,B)-3.
def plan(m,B,J,mid=14.):
    w,c,re,s=m; L,a1,a2,a3=draws(B,mid=mid); mu=np.log1p(np.maximum(L,-50)/100)+sT**2/2-bill; add=(w*mu+(a1*c/.10+a2*re+a3*s)/100)/365; z=t+w*(xt-xt.mean())+c*k_+re*r_+s*c_; return paths(J,z,add)
GR=[(round(w,2),c,re,s) for w in np.arange(.0,1.0001,.02) for c in(0.,.04,.08,.10) for re in(0.,.2,.4) for s in(0.,.10,.20) if .9*w+c+re+s<=1.0001]
R0=np.array([(100*cagr(book(*m)),100*mdd(book(*m))) for m in GR]); Bg,Bf=1000,4000; Jg=cboot(n,Bg,seed=8); Jg=np.concatenate([Jg,cboot(n,Bg,seed=9)],1)[:,:3650]; Jf=np.concatenate([cboot(n,Bf,seed=18),cboot(n,Bf,seed=19)],1)[:,:3650]
PG=np.array([[np.median(q[:,0]),np.median(q[:,1]),np.quantile(q[:,1],.8)] for q in(plan(m,Bg,Jg) for m in GR)]); print(len(GR),'mixes')
@njit(cache=True)
def _sm(Z,m,s,per):
    B,N=Z.shape; o=np.empty(B)
    for b in range(B):
        e=pk=f=0.
        for i in range(N): e+=m/per+s*Z[b,i]/per**.5; pk=max(pk,e); f=max(f,pk-e)
        o[b]=100*(1-np.exp(-f))
    return np.median(o)
Zs=np.random.default_rng(6).standard_normal((600,3650)).astype(np.float64)
def need(F,yrs,R=.30):                                                                    # Sharpe a smooth whole book needs: middle return R, middle fall F
    lo,hi=.2,20.; Z=Zs[:,:int(365*yrs)]; Rl=np.log(1+R)
    for _ in range(30): S=(lo+hi)/2; s=(Rl-bill)/S; lo,hi=(S,hi) if _sm(Z,Rl,s,365.)>F else (lo,S)
    return lo
N1={y:need(1,y) for y in(5.5,10)}; O['Sharpe a whole book needs for 30/1']=N1
def nm(m): return ', '.join(x for x in(f'{100*m[0]:.0f}% trend',f'{100*m[1]:.0f}% crash dollars' if m[1] else '',f'{100*m[2]:.0f}% fund reserve' if m[2] else '',f'{100*m[3]:.0f}% insurance fund' if m[3] else '',f'{100*(1-.9*m[0]-sum(m[1:])):.0f}% T-bills') if x)
LS={'Bitcoin -50% in a day':(-21.25,-54.5),'Bitcoin -40%, gold -15%':(-23.4,-41.),'exchange fails, quiet day':(-40.,-100.)}
rows=[]
for ins in(0,1):
    ok0=np.array([(m[3]==0 or ins) for m in GR]); crash=np.array([m[1] for m in GR]); ws=np.array([m[0] for m in GR])
    for F in(1,2,3,5,7.5,10):
        ok=ok0&(23*crash<=F+1e-9); pick={'past':(R0[:,1]<F,R0[:,0]),'planned, typical fall at target':(PG[:,1]<F,PG[:,0]),'planned, 80% sure':(PG[:,2]<F,PG[:,0])}
        for rule,(c1,v) in pick.items():
            j=np.flatnonzero(ok&c1); i=j[np.argmax(v[j])]; m=GR[i]; q=plan(m,Bf,Jf); q2=plan(m,Bf,Jf,15.1); z=book(*m)-t; ps=(np.median(q[:,0])/100-bill)/ (z.std()*365**.5); nf=need(F,5.5)
            rows.append(dict(target=F,insurance_fund=bool(ins),sized_by=rule,mix=nm(m),trend=m[0],crash=m[1],reserve=m[2],insurance=m[3],past_return=R0[i,0],past_fall=R0[i,1],planned_return=np.median(q[:,0]),planned_low=np.quantile(q[:,0],.05),planned_high=np.quantile(q[:,0],.95),planned_return_best_costs=np.median(q2[:,0]),typical_fall_5y=np.median(q[:,1]),typical_fall_10y=np.median(q[:,3]),bad_fall_5y_1in20=np.quantile(q[:,1],.95),bad_fall_10y_1in20=np.quantile(q[:,3],.95),chance_under_target_5y=100*np.mean(q[:,1]<F),chance_under_target_10y=100*np.mean(q[:,3]<F),chance_30_5y=100*np.mean(q[:,0]>=30),chance_30_and_target=100*np.mean((q[:,0]>=30)&(q[:,1]<F)),chance_loss_5y=100*np.mean(q[:,0]<0),points_missing_to_30=30-np.median(q[:,0]),sharpe_of_mix_planned=ps,extra_unlinked_sharpe_for_30_at_target=(max(nf**2-ps**2,0))**.5,extra_unlinked_sharpe_for_30_1=(max(N1[5.5]**2-ps**2,0))**.5,**{k:round(m[0]*a+m[1]*b,1) for k,(a,b) in LS.items()},insurance_minus30=-30*m[3]))
Fz=pd.DataFrame(rows); Fz.to_csv(OUT+'frontier.csv',index=False,float_format='%.2f'); pd.set_option('display.width',300,'display.max_columns',40,'display.max_colwidth',75); print(Fz[['target','insurance_fund','sized_by','mix','past_return','past_fall','planned_return','planned_low','planned_high','planned_return_best_costs','typical_fall_5y','typical_fall_10y','bad_fall_10y_1in20','chance_under_target_5y','chance_under_target_10y','chance_30_5y','chance_30_and_target','extra_unlinked_sharpe_for_30_at_target']].round(1).to_string()); print(N1)
# checks: plain trend at full size against falls/ (26, 18 to 42 for MINT over 9.75 years at 14%); long history instead of 2020 on
q=plan((1.,0.,0.,0.),Bf,Jf); O['full trend at planning level']=dict(ret=float(np.median(q[:,2])),fall5=float(np.median(q[:,1])),fall10=float(np.median(q[:,3])),range10=[float(np.quantile(q[:,3],a)) for a in(.05,.95)]); L15=K.ledger(M3,m2['wb'],m2['wg'],'best').total['2015-10':]; x15=(L15-rf(M3)).values; t15=rf(M3).values; Jl=np.concatenate([cboot(len(x15),Bf,seed=18),cboot(len(x15),Bf,seed=19)],1)[:,:3650]; L,_,_,_=draws(Bf); s15=x15.std()*365**.5; q=paths(Jl,t15+x15-x15.mean(),(np.log1p(L/100)+s15**2/2-t15.mean()*365)/365); O['same, days since October 2015']=dict(fall5=float(np.median(q[:,1])),fall10=float(np.median(q[:,3])),range10=[float(np.quantile(q[:,3],a)) for a in(.05,.95)]); print(clean({k:v for k,v in O.items()}))
save('p3',O)
