"""Task 3: how much time pairing saves, when, and how long the paper tests need."""
import numpy as np,pandas as pd,json
from scipy.stats import norm
from scipy.optimize import brentq
O={};Y=365;Z=norm.ppf(.95)+norm.ppf(.8);R=np.random.default_rng(5)
rd=lambda p:pd.read_csv(p,index_col=0,parse_dates=True)
a=rd('/home/user/w/run/front/candidate_daily.csv');g=rd('/home/user/w/run/front/regulated_daily.csv');f=rd('/home/user/w/run/review2/first.csv');c=rd('../../grand2/challenger/out/daily.csv');w=rd('../../grand2/forced2/out/daily.csv');rs=rd('../../grand2/reserves/out/daily.csv')
def yerr(x,B): 
    x=np.asarray(x)-np.mean(x);T=len(x)
    if B==1: return x.std()*np.sqrt(Y)*100
    cs=np.concatenate([[0],np.cumsum(np.r_[x,x])]);s=cs[np.arange(T)+B]-cs[:T];return np.sqrt((s**2).mean()/B*Y)*100      # overlapping circular block sums
yrs=lambda s,e:(Z*s/e)**2
x,y=f['cand'].align(f['mint60'],join='inner');k=x.notna()&y.notna();x=x[k];y=y[k]
r={}
for B in (1,30,91):
    s1,s2,sd=yerr(x,B),yerr(y,B),yerr(x-y,B);rho=(s1*s1+s2*s2-sd*sd)/2/s1/s2;m=(x-y).mean()*Y*100
    r[f'block {B}']=dict(s1=round(s1,2),s2=round(s2,2),paired=round(sd,2),link=round(rho,3),gain=round(m,2),years_paired=round(yrs(sd,m),1),years_separate=round(yrs(np.hypot(s1,s2),m),1),ratio=round((s1*s1+s2*s2)/sd**2,1))
O['claim rebuilt: candidate against 60% MINT']=r
h=[(x-y).iloc[i:i+365] for i in range(0,len(x)-364,365)];O['paired difference by year: gain, daily link']=[[round(q.mean()*Y*100,1),round(float(np.corrcoef(x[q.index],y[q.index])[0,1]),3)] for q in h]
O['decay with the link, equal swings s: time against separate records, and years for 1, 2, 3 points at s=9%']={rho:dict(times_faster=round(1/(1-rho),1),years={e:round(yrs(9*np.sqrt(2*(1-rho)),e),1) for e in (1,2,3)}) for rho in (.99,.95,.9,.8,.7,.5,0)}
O['unequal swings: s2 = k x s1, link .95, times faster']={k:round((1+k*k)/(1+k*k-1.9*k),1) for k in (1,.9,.8,.6,.4)}
# fat tails, bursts, autocorrelation: real rejections and power of a t on 30-day sums, 3 years, planned for 80%
def sim(kind,mu,n=6000,T=1095):
    if kind=='normal': e=R.standard_normal((n,T))
    elif kind=='t3': e=R.standard_t(3,(n,T))/np.sqrt(3)
    elif kind=='bursts': 
        h=np.zeros((n,T));u=R.standard_normal((n,T))*.2;h[:,0]=u[:,0]/.2
        for t in range(1,T): h[:,t]=.98*h[:,t-1]+u[:,t]
        e=R.standard_normal((n,T))*np.exp(h/2);e/=np.sqrt(np.exp(1/2*(.04/(1-.98**2))))
    elif kind in('rare wins','rare losses'):
        j=(R.random((n,T))<.02)-.02;j=j/np.sqrt(.02*.98);e=(.5*R.standard_normal((n,T))+np.sqrt(.75)*j)*(1 if kind=='rare wins' else -1)
    elif kind.startswith('ar'): 
        p=float(kind[2:]);e=R.standard_normal((n,T))
        for t in range(1,T): e[:,t]+=p*e[:,t-1]
        e*=np.sqrt(1-p*p)
    e=e+mu;out=[]
    for B in (1,30): s=e[:,:T//B*B].reshape(n,-1,B).sum(2);t=s.mean(1)/s.std(1,ddof=1)*np.sqrt(s.shape[1]);from_t=__import__('scipy.stats',fromlist=['t']).t.ppf(.95,s.shape[1]-1);out.append(round(float((t>from_t).mean()),3))
    return out
mu=Z/np.sqrt(1095);O['share of tests that pass, 5% planned / 80% planned: [daily error, 30-day error]']={k:[sim(k,0),sim(k,mu)] for k in ('normal','t3','bursts','rare wins','rare losses','ar0.1','ar0.2','ar-0.1')}
O['time multiplier for serial link p of the difference']={p:round((1+p)/(1-p),2) for p in (-.2,-.1,.05,.1,.2)}
# real paired differences: tails, serial link, months for 1,2,3 points
cc=c.columns.tolist();S={'candidate less 60% MINT':x-y,'200-day rule less MINT (FWD-LONG200)':f['mint200']-f['mint'],'regulated reserve less T-bills (FWD-REGULATED), whole reserve':g['regulated reserve']-a['T-bills'],
 'funding reserve less T-bills (FWD-RESERVE like)':a['income book']-a['T-bills'],'fund reserve less T-bills':rs['reserve_funds_50k']-rs['tbill'],'regulated MINT less MINT':rs['mint_regulated']-f['mint'],'crash orders, whole account':w['b_coin_pairs_unhedged']['2020':],'MINT less T-bills':f['mint']-a['T-bills']}
for n in cc:
    if n in('CORE','GROWTH'): 
        m=c['MINT'] if 'MINT' in c else f['mint'];tb=a['T-bills'];e1=(c[n]-tb).dropna();e2=(m-tb).reindex(e1.index);S[n+' less MINT']=(c[n]-m);k=e1.std()/e2.std();S[n+' less MINT cut to its swing']=e1-k*e2
q={}
for n,v in S.items():
    v=v.dropna();v=v[v.index<'2025-07-01'];s=[yerr(v,B) for B in (1,30,91)];sm=max(s[1:]);u=v['2022':]
    q[n]=dict(past=round(v.mean()*Y*100,2),error_1y={'day':round(s[0],2),'30d':round(s[1],2),'91d':round(s[2],2)},since2022=round(max(yerr(u,30),yerr(u,91)),2),serial=round(float(v.autocorr(1)),2),kurt=round(float(v.kurt()),0),months={e:round(12*yrs(sm,e)) for e in (1,2,3)},months_quiet_since2022={e:round(12*yrs(max(yerr(u,30),yerr(u,91)),e)) for e in (1,2,3)})
O['paper tests']=q
# planned looks
def looks(K,shape,mu=0.,cst=None,n=400000,fut=None,seed=3):
    r=np.random.default_rng(seed);z=r.standard_normal((n,K));t=np.arange(1,K+1)/K;W=np.cumsum(z,1)/np.sqrt(K)+mu*t;Zs=W/np.sqrt(t);b=cst/np.sqrt(t) if shape=='OBF' else np.full(K,cst)
    hit=Zs>b;st=np.where(hit.any(1),hit.argmax(1),K-1)
    if fut is not None:
        lo=(Zs<fut)&(t<1);fl=np.where(lo.any(1),lo.argmax(1),K);win=hit.any(1)&(hit.argmax(1)<fl);st=np.where(win,hit.argmax(1),np.minimum(fl,K-1));return win.mean(),((st+1)/K).mean()
    return hit.any(1).mean(),((st+1)/K).mean()
L={}
for K in (2,3,5):
    for sh in ('OBF','flat'):
        cs=brentq(lambda q:looks(K,sh,0,q)[0]-.05,1.4,3,xtol=.002);mu=brentq(lambda m:looks(K,sh,m,cs)[0]-.8,1.5,4,xtol=.005);p,e=looks(K,sh,mu,cs);p0,e0=looks(K,sh,0,cs);lng=(mu/Z)**2;fu=looks(K,sh,0,cs,fut=0.);fp=looks(K,sh,mu,cs,fut=0.)
        L[f'{K} looks {sh}']=dict(mark=round(cs,3),false=round(p0,4),longest=round(lng,3),mean_time_if_true=round(lng*e,2),mean_time_if_nothing=round(lng*e0,2),with_stop_below_zero=dict(power=round(fp[0],3),false=round(fu[0],3),time_true=round(lng*fp[1],2),time_nothing=round(lng*fu[1],2)))
# the marks the forward tests really use: p < .0167 at each of 3 looks, errors widened 1.5 times
cst=norm.ppf(1-.0167)*1.5;pw=lambda m:looks(3,'flat',m,cst)[0];mu=brentq(lambda m:pw(m)-.8,1.5,8,xtol=.01);L['FWD-RESERVE and FWD-REGULATED marks (.0167 each, error x1.5)']=dict(false=round(looks(3,'flat',0,cst)[0],4),time_against_plain_test=round((mu/Z)**2,2))
cst=norm.ppf(1-.0167);mu=brentq(lambda m:pw(m)-.8,1.5,8,xtol=.01);L['same without the 1.5']=dict(false=round(looks(3,'flat',0,cst)[0],4),time_against_plain_test=round((mu/Z)**2,2))
O['planned looks']=L
json.dump(O,open('out/paired.json','w'),indent=1,default=float)
for k,v in O.items():
    print('##',k)
    if isinstance(v,dict):
        for i,j in v.items(): print('  ',i,json.dumps(j,default=float))
    else: print('  ',json.dumps(v,default=float))
v=((a['candidate, BTC+ETH income']-a['60% MINT+200 + T-bills'])/.4).dropna();u=v['2022':]
e=max(yerr(v,30),yerr(v,91));e2=max(yerr(u,30),yerr(u,91))
X=dict(past=round(v.mean()*36500,2),past_since2022=round(u.mean()*36500,2),error=round(e,2),since2022=round(e2,2),months={i:round(12*yrs(e,i)) for i in (1,2,3)},months_since2022={i:round(12*yrs(e2,i)) for i in (1,2,3)})
O['FWD-RESERVE, BTC and ETH, on the reserve money']=X;print(X)
# how sure is "8.3 years" itself: past gain one error either side
m=(x-y).mean()*36500;s=yerr(x-y,91);se=s/np.sqrt(len(x)/365);O['years at past gain, and one error either side']=[round(yrs(s,q),1) for q in (m+se,m,m-se)]+[round(m,2),round(se,2)];print(O['years at past gain, and one error either side'])
json.dump(O,open('out/paired.json','w'),indent=1,default=float)
o={}
for lab,q in (('all',v),('since 2022',u)):
    for B in (1,30,91): s=yerr(q,B);o[f'{lab} block {B}']=dict(error=round(s,2),months_for_2p5=round(12*yrs(s,2.5)),with_the_tests_own_marks=round(12*yrs(s,2.5)*L['FWD-RESERVE and FWD-REGULATED marks (.0167 each, error x1.5)']['time_against_plain_test']))
O['FWD-RESERVE says 2.5 points are found in 36 months']=o;print(json.dumps(o))
json.dump(O,open('out/paired.json','w'),indent=1,default=float)
