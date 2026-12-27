"""After the look: how fragile are the three passes? Nothing here changes the choice."""
from rules import *
L=load('conf');fam={x['name']:x['fam'] for x in L};O={};E=[post(x)[0] for x in L]
def books(L,E,mult=1.,keep=None):
    if mult!=1:
        L=[dict(x,kz=x['kz']*mult) for x in L]
    I=[i for i,x in enumerate(L) if keep is None or keep(x)];L=[L[i] for i in I];E=[E[i] for i in I];f={x['name']:x['fam'] for x in L};b=lambda W:book(panel(L,W),f)
    return b([hold(x) for x in L]),b(share(L,[shift2(e,.5) for e in E])),b(share(L,[srmean(x,3) for x in L])),b([band(x,e) for x,e in zip(L,E)])
def t(k,B,L_=12,sl=None,seed=1):
    h,s,m,f=[q if sl is None else q[sl] for q in B];O[k]=dict(T1=boot(s-h,L=L_,seed=seed),T2=boot(s-m,L=L_,seed=seed),T3=boot(f-h,L=L_,seed=seed));print(f'{k:38s}',' '.join(f"{a} {v['pts']:5.2f} ({v['se']:.2f}) p {v['p']:.4f}" for a,v in O[k].items()),flush=True)
B=books(L,E);t('as registered',B)
for l in (3,6,24,36,60): t(f'blocks of {l} months',B,l)
for s in (2,3): t(f'other seed {s}',B,seed=s)
for m in (0,2,4): t(f'switching cost x{m}',books(L,E,m))
t('to 1989',B,sl=slice(None,'1989'));t('1990 to 2002',B,sl=slice('1990','2002'));t('2003 to 2014',B,sl=slice('2003','2014'));t('2015 on',B,sl=slice('2015',None))
AN={'Momentum','Quality','Profitability','Low Risk','Profit Growth','Seasonality','Short-Term Reversal'}
t('share anomalies only',books(L,E,keep=lambda x:x['fam'] in AN));t('everything else',books(L,E,keep=lambda x:x['fam'] not in AN));t('without coin funding',books(L,E,keep=lambda x:x['fam']!='coin funding'))
# settings around the frozen one, on the confirmation families (description)
for r in (.03,.3): t(f'death rate {r}',books(L,[post(x,r)[0] for x in L]))
t('one more day late',books(L,[np.r_[.5,e[:-1]] for e in E]))
# dev and confirmation together
D=load('dev');t('development and confirmation together',books(D+L,[post(x)[0] for x in D]+E))
def sh(x): return x['z'][x['adm']:].mean()*np.sqrt(x['A'])
A=D+L;[x.setdefault('label',label(x)) for x in A];W=[band(x,post(x)[0]) for x in A];O['all incomes']=deaths(A,W);print(O['all incomes'])
# does the filter's delay match the limit? for each dead income: Sharpe before and after -> best delay at one false alarm in 20 years
from scipy.optimize import brentq
dl=[];li=[]
for x,w in zip(A,W):
    l=x['label']
    if l['kind']!='dead': continue
    I=(l['before']-l['after'])**2/2;b=brentq(lambda b:(np.exp(b)-b-1)/I-7,1e-6,60);li.append(12*(np.exp(-b)+b-1)/I);off=np.flatnonzero(w[l['tau']:]<.5);dl.append(off[0]/x['A']*12 if len(off) else 12*(len(w)-l['tau'])/x['A'])
O['delay of the filter / best in theory, months, dead incomes']=[round(float(np.median(dl)),0),round(float(np.median(li)),0),len(dl)];print(O['delay of the filter / best in theory, months, dead incomes'])
json.dump(O,open('out/fragile.json','w'),indent=1,default=float)
