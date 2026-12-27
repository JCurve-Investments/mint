import json,numpy as np,pandas as pd
from scipy.stats import norm
R=np.random.default_rng(7); out={}
a=pd.read_csv('/home/user/w/run/front/candidate_daily.csv',index_col=0,parse_dates=True); g=pd.read_csv('/home/user/w/run/front/regulated_daily.csv',index_col=0,parse_dates=True)
f=pd.read_csv('/home/user/w/run/review2/first.csv',index_col=0,parse_dates=True)
bt=pd.read_csv('/home/user/w/data/raw/y_GLD.csv') if False else None
def bse(x,B=91,n=2000):
    x=np.asarray(x);T=len(x);k=T//B+1
    ix=(R.integers(0,T,(n,k))[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T]%T
    return x[ix].mean(1).std()
def row(x,name):
    x=x.dropna().values;m=x.mean()*365;s=bse(x)*365*np.sqrt(len(x)/365)   # one-year error
    z=norm.ppf(.95)+norm.ppf(.8); yrs=lambda e:round((z*s/e)**2,1) if e>0 else None
    return dict(name=name,per_year=round(100*m,2),one_year_error=round(100*s,2),years_if_past_size=yrs(m),years_if_half=yrs(m/2))
tb=g['regulated reserve']*0+.026/365
if 'T-bills' in a: tb=a['T-bills']
rows=[]
S=f['mint'];
rows.append(row(S-tb,'MINT above T-bills'))
rows.append(row(f['mint200']-S,'200-day rule minus MINT, paired'))
rows.append(row(g['regulated reserve']-tb.reindex(g.index),'regulated reserve above T-bills'))
rows.append(row(a['income book']-tb,'exchange funding book above T-bills'))
rows.append(row(f['cand']-f['mint60'],'exchange candidate minus 60% MINT + T-bills, paired'))
rows.append(row(g['60% MINT+200 + regulated']-g['60% MINT+200 + T-bills'],'regulated candidate minus same without reserve, paired'))
# unpaired: two separate records
x=f['cand'];y=f['mint60'];d=row(x-y,'');sx=row(x,'')['one_year_error'];sy=row(y,'')['one_year_error']
rows.append(dict(name='same comparison, two separate records',per_year=d['per_year'],one_year_error=round((sx**2+sy**2)**.5,2),years_if_past_size=round((2.486*(sx**2+sy**2)**.5/d['per_year'])**2,1)))
out['rows']=rows
# control variate: hedge out raw BTC and gold daily returns
px=pd.read_csv('/tmp/e8/raw/y_GLD.csv'); print(px.columns.tolist()[:4])
from pathlib import Path
cv=a['hold half and half']
c={}
for nm,s in {'MINT above T-bills':S-tb,'200-day minus MINT':f['mint200']-S,'exchange candidate minus 60%':f['cand']-f['mint60'],'regulated reserve':g['regulated reserve']-tb.reindex(g.index)}.items():
    j=pd.concat([s,cv],axis=1).dropna();r=np.corrcoef(j.values.T)[0,1];c[nm]=dict(link=round(r,3),time_saved=round(r*r,3))
out['control_variate']=c
# sequential: three looks O'Brien-Fleming one-sided 5%: simulate
def obf(cst,mu,n=200000):
    z=R.standard_normal((n,3));t=np.array([1,2,3])/3;W=np.cumsum(z,1)/np.sqrt(3)+mu*t;Z=W/np.sqrt(t);b=cst/np.sqrt(t)
    hit=Z>b; first=np.where(hit.any(1),hit.argmax(1),2); return hit.any(1).mean(),((first+1)/3).mean()
from scipy.optimize import brentq
R=np.random.default_rng(1);cs=brentq(lambda c:(globals().__setitem__('R',np.random.default_rng(1)),obf(c,0)[0])[1]-.05,1.5,2.2,xtol=.002)
R=np.random.default_rng(2);mu=brentq(lambda m:(globals().__setitem__('R',np.random.default_rng(2)),obf(cs,m)[0])[1]-.8,1,4,xtol=.01)
R=np.random.default_rng(3);p,e=obf(cs,mu);p0,_=obf(cs,0)
# add futility: stop if Z<0 at look 2
out['sequential']=dict(boundary=round(cs,3),false_alarm=round(p0,4),longest_time_vs_fixed=round((mu/2.486)**2,3),expected_time_vs_fixed=round((mu/2.486)**2*e,3))
out['markets']={f"link {r}":{n:round((1+(n-1)*r)/n,3) for n in (2,5,10,30)} for r in (0,.1,.3)}
# questions with larger signals: swing of reserve vs, volatility
j=pd.concat([S,g['60% MINT+200 + regulated'],g['60% MINT + T-bills']],axis=1).dropna();j.columns=list('abc')
def vol_years(x,y):
    q=[];x=x.values;y=y.values
    for w in (91,182,365,730):
        ix=np.arange(0,len(x)-w,30);dd=[np.log(x[i:i+w].std()/y[i:i+w].std()) for i in ix];q.append((w,round(float(np.mean(dd)),3),round(float(np.std(dd)),3),round(float(np.mean(np.array(dd)>0)),2)))
    return q
out['swing_question']={'MINT against regulated candidate: log ratio of swings by window':vol_years(j.a,j.b),'regulated candidate against 60% MINT + T-bills':vol_years(j.c,j.b)}
json.dump(out,open('validation/out/v.json','w'),indent=1);print(json.dumps(out,indent=0))
