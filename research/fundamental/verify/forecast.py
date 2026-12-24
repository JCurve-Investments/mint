"""R4: selection (deflated Sharpe, chance of overfitting) and the forecast formula fixed in PLAN.md."""
import sys, json, itertools; sys.path.insert(0,'/home/user/mint/research/fundamental/verify')
from rebuild import *
from scipy import stats as st
K=dict(gross=True,rawcap=True,simple=True,adjust=False); R={}; H='/home/user/mint/research/fundamental/verify/'
P=pd.read_parquet(O+'parts.parquet')['2015-10-01':'2025-06-30']; T=tb().shift(1).reindex(P.index); best=.5*P.rb+.5*P.rg; ex=best-T/365
# grid of variants
Bs={}; Gs={}
for look in (10,15,20,30,45,60,90,120):
    for tv in (.3,.4,.6):
        for hh in ((0,),(12,),(0,6,12,18)): Bs[(look,tv,hh)]=btc(look=look,tv=tv,hours=hh,**K)[0].r.reindex(P.index).fillna(0).values
for f,s in ((20,100),(50,200),(100,250)): Gs[(f,s)]=gold(fast=f,slow=s,start='2014-09-29' if s<250 else '2014-01-01',**K).r.reindex(P.index).fillna(0).values
V={(a,b):.5*Bs[a]+.5*Gs[b]-T.values/365 for a in Bs for b in Gs}; X=np.array(list(V.values())); keys=list(V); S=X.mean(1)/X.std(1)*365**.5; i0=keys.index(((30,.4,(0,6,12,18)),(50,200)))
R['grid']=dict(n=len(S),mint_sharpe=round(float(S[i0]),2),median=round(float(np.median(S)),2),sd=round(float(S.std()),3),max=round(float(S.max()),2),mint_rank_from_top=int((S>S[i0]).sum()+1)); C=np.corrcoef(X); ev=np.linalg.eigvalsh(C); R['grid']['effective_independent']=round(float(ev.sum()**2/(ev**2).sum()),1); print(R['grid'])
n=X.shape[1]; k=16; B=[x for x in np.array_split(np.arange(n),k)]; m=np.array([X[:,b].sum(1) for b in B]); q=np.array([(X[:,b]**2).sum(1) for b in B]); L=np.array([len(b) for b in B]); lam=[]; oos=[]; iss=[]
for c in itertools.combinations(range(k),k//2):
    a=np.array(c); z=np.setdiff1d(np.arange(k),a); f=lambda j:(m[j].sum(0)/L[j].sum())/np.sqrt(q[j].sum(0)/L[j].sum()-(m[j].sum(0)/L[j].sum())**2)*365**.5
    s1,s2=f(a),f(z); j=s1.argmax(); lam.append((s2<=s2[j]).mean()); oos.append(s2[j]); iss.append(s1[j])
lam=np.array(lam); R['overfitting']=dict(pbo=round(float((lam<=.5).mean()),3),picked_in_sample=round(float(np.mean(iss)),2),same_out_of_sample=round(float(np.mean(oos)),2)); print(R['overfitting'])
def dsr(x,N,sd): # sd = spread of yearly Sharpe across tries
    x=np.asarray(x); T_=len(x); s=x.mean()/x.std(); g=st.skew(x); kk=st.kurtosis(x,fisher=False); e=.5772; s0=sd/365**.5*((1-e)*st.norm.ppf(1-1/N)+e*st.norm.ppf(1-1/(N*np.e))); return float(st.norm.cdf((s-s0)*np.sqrt(T_-1)/np.sqrt(1-g*s+(kk-1)/4*s*s))),float(s0*365**.5)
nul=(365/n)**.5
for per,x in (('2015-10 to 2025-06',ex),('2020-01 to 2025-06',ex['2020-01-01':'2025-06-26'])):
    nn=(365/len(x))**.5; R['deflated '+per]=dict(sharpe=round(float(x.mean()/x.std()*365**.5),2),**{f'{N} tries':[round(v,3) for v in dsr(x,N,nn)] for N in (10,50,340,700)},**{f'{N} tries, spread as in the grid':[round(v,3) for v in dsr(x,N,float(S.std()))] for N in (50,340)}); print(per,R['deflated '+per])
# ---- forecast
Fj=json.load(open(H+'r4_future.json')); C1=json.load(open(H+'r4_c1.json'))['C1']
pay=(P.rb-(-(P.wb.shift(1).fillna(0)-.75)*.03/365-.01/365)); tr=pay-P.wb.shift(1).fillna(0)*T/365          # Bitcoin trend, price and cost only, above T-bills on money used
gd=P.pg+(P.rg-P.pg-(1-P.wg.shift(1).fillna(0))*(T-.0025)/365)-P.wg.shift(1).fillna(0)*T/365                    # gold trend, price and cost only, above T-bills
sh=lambda x:float(x.mean()/x.std()*365**.5); N_=dict(btc=max(1,1),); emax=lambda N:(1-.5772)*st.norm.ppf(1-1/N)+.5772*st.norm.ppf(1-1/(N*np.e))
sb=float(np.std([ (Bs[a]).mean()/Bs[a].std()*365**.5 for a in Bs])); sg=float(np.std([Gs[a].mean()/Gs[a].std()*365**.5 for a in Gs]))
own_b=sh(tr); early=Fj['Bitcoin 2011-04']['sharpe']; yb=len(P)/365; ye=4.3; own14=(own_b*yb+early*ye)/(yb+ye); defl_b=own14-sb*emax(50); se_b=(1/(yb+ye))**.5
co=Fj['coins, Bitcoin rule']; pr_b=co['mean_sharpe']; true_sd=max(co['sd']**2-1/co['mean_years'],.15**2)**.5; prsd_b=(co['se_of_mean']**2+true_sd**2+.2**2)**.5
gl=Fj['gold itself, all years']['mean_sharpe']; defl_g=gl-sg*emax(20); yg=23.8; own_g=(defl_g*yg+C1['sharpe_ex']*29)/(yg+29); se_g=(1/(yg+29))**.5
fu=Fj['18 other futures, gold rule']; me=Fj['other metals, gold rule']; pr_g=(fu['mean_sharpe']*18+me['mean_sharpe']*4)/22; prsd_g=(.07**2+.10**2+.15**2)**.5
post=lambda a,s,b,t:((a/s**2+b/t**2)/(1/s**2+1/t**2),(1/(1/s**2+1/t**2))**.5)
mb,sdb=post(defl_b,se_b,pr_b,prsd_b); mg,sdg=post(own_g,se_g,pr_g,prsd_g); l=slice('2023-07-01','2025-06-30'); vb,vg=float(P.rb[l].std()*365**.5),float(P.rg[l].std()*365**.5); wb,wg=float(P.wb['2020':].mean()),float(P.wg['2020':].mean())
tbn=float(tb().iloc[-1]); fn=Fj['funding']['last24_median']/100
base_b=wb*tbn+(.75-wb)*fn-.01; base_g=tbn-(1-wg)*.0025-wg*.004; extra=.002
mu=.5*(mb*vb+base_b)+.5*(mg*vg+base_g)-extra
R['forecast inputs']=dict(btc_own_since_2015=own_b,btc_own_2011_on=own14,btc_after_selection=defl_b,btc_other_markets=pr_b,btc_prior_sd=prsd_b,btc_expected_sharpe=mb,btc_sharpe_sd=sdb,btc_half_vol=vb,gold_own=gl,gold_after_selection_and_1971=own_g,gold_other=pr_g,gold_expected_sharpe=mg,gold_sharpe_sd=sdg,gold_half_vol=vg,avg_btc=wb,avg_gold=wg,tbill=tbn,funding=fn,parts_points=dict(btc_trend=50*mb*vb,gold_trend=50*mg*vg,btc_bill_and_pair=50*base_b,gold_bills=50*base_g,delay_and_spread=-100*extra),expected_simple_return=100*mu)
print(json.dumps(R['forecast inputs'],default=lambda o:round(float(o),3),indent=0))
g=np.random.default_rng(11); xb=(P.rb-P.rb.mean()).values.copy(); xg=(P.rg-P.rg.mean()).values.copy(); xb*=vb/(xb.std()*365**.5); xg*=vg/(xg.std()*365**.5)
def sim(years,n=6000,mb=mb,mg=mg,rec=False,fall=(10,15,20,25)):
    T_=int(365*years); L=91; k=T_//L+1; o=[]; 
    for _ in range(n):
        a=g.integers(0,len(xb)-L,k); j=(a[:,None]+np.arange(L)).ravel()[:T_]; sB,sG=g.normal(mb,sdb),g.normal(mg,sdg); vs=np.exp(g.normal(0,.2)); r=.5*(vs*xb[j]+(sB*vb*vs+base_b)/365)+.5*(xg[j]+(sG*vg+base_g)/365)-extra/365; e=np.cumprod(1+r); dd=(e/np.maximum(np.maximum.accumulate(e),1)-1).min(); o.append((100*(e[-1]**(1/years)-1),(r.mean()-tbn/365)/r.std()*365**.5,r.mean()/r.std()*365**.5,100*dd))
    o=np.array(o); f=lambda c:[round(float(v),2) for v in np.percentile(o[:,c],[5,25,50,75,95])]; return dict(return_pct=f(0),mean_return=round(float(o[:,0].mean()),1),sharpe_above_tbills=f(1),sharpe_as_published=f(2),worst_fall=f(3),chance_of_loss=round(float((o[:,0]<0).mean()),3),chance_below_tbills=round(float((o[:,0]<100*tbn).mean()),3),chance_of_25_7_or_more=round(float((o[:,0]>=25.7).mean()),3),**{f'chance_fall_over_{x}':round(float((o[:,3]<-x).mean()),3) for x in fall})
for y in (1,5): R[f'forecast {y}y']=sim(y); print(y,R[f'forecast {y}y'])
print('if the record continued:'); R['forecast 1y if own record since 2015 continued']=sim(1,3000,mb=own_b,mg=gl); print(R['forecast 1y if own record since 2015 continued'])
print('other markets only:'); R['forecast 5y with other markets only']=sim(5,3000,mb=pr_b,mg=pr_g); print(R['forecast 5y with other markets only'])
# cross-check written after the first forecast was seen: exposure x assumed Bitcoin rise + half the past timing gain
px=btc6(); px=px[px.index.hour==0].pct_change().shift(-1).reindex(P.index).fillna(0); w0=P.wb.shift(1).fillna(0); tg=36500*float((tr-w0.mean()*(px-T/365)).mean()); R['timing gain on Bitcoin half since Oct 2015']=tg
for bx in (0.,.2,.4,.6):
    m_=(wb*bx+.5*tg/100)/vb; R[f'cross-check Bitcoin {int(100*bx)} points a year above T-bills']=dict(btc_half_sharpe=round(m_,2))|{f'{y}y':sim(y,2500,mb=m_) for y in (1,5)}; z=R[f'cross-check Bitcoin {int(100*bx)} points a year above T-bills']; print(bx,round(tg,1),z['btc_half_sharpe'],z['5y']['return_pct'],z['5y']['worst_fall'],z['5y']['sharpe_above_tbills'],z['1y']['return_pct'])
# would the same formula have worked before? own record to date, same shrinkage, against what followed
for cut in ('2018-12-31','2019-12-31','2020-12-31','2021-12-31','2022-12-31'):
    a,b=tr[:cut],tr[cut:]; y1=len(a)/365; o_=(sh(a)*y1+early*ye)/(y1+ye)-sb*emax(50); pm,_=post(o_,(1/(y1+ye))**.5,pr_b,prsd_b); R['formula at '+cut]=dict(expected=round(pm,2),followed=round(sh(b),2),se=round((365/len(b))**.5,2)); print(cut,R['formula at '+cut])
json.dump(R,open(H+'r4_forecast.json','w'),indent=1,default=float)
