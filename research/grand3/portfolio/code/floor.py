"""Limited loss from real Deribit trades (April 2019 to June 2025): what a dollar of near-the-money options paid back, and T-bills plus participation."""
from designs import *; import json, collections
px=btc(); H=pd.read_parquet(X.R+'dd/btc6.parquet').px
D_=collections.defaultdict(dict)
for l in open('/home/user/w/data/raw/skew.jsonl'):
    d,i,t=json.loads(l)
    if d>='2025-07': continue
    _,e,k,c=i.split('-'); ex=pd.to_datetime(e,format='%d%b%y')+pd.Timedelta('8h'); q=np.array([x[1] for x in t]); v=np.array([x[2] for x in t])
    if not v.sum()>0: continue
   
    D_[(ex,c)].setdefault(d,[]).append((float(k),float((q*v).sum()/v.sum()),float(v.sum())))
hourly=pd.read_csv(X.R+'grand_reg/cb_BTC-USD.csv'); cb=pd.Series(hourly.c.values,pd.to_datetime(hourly.t+3600,unit='s')).sort_index(); cb=cb[~cb.index.duplicated()&(cb.index<=T('2025-07-01'))]; at=lambda t:float(cb.asof(t))
on=pd.Series(W1.mean(0).reshape(len(DAYS),4).mean(1),DAYS)
rows=[]
for (ex,c),dd in sorted(D_.items()):
    if ex>T('2025-06-30'): continue
    d0=min(dd,key=lambda d:abs((ex-T(d)).days-21)); n=(ex-T(d0)).days
    if not 14<=n<=30: continue
    S=at(T(d0)+pd.Timedelta('12h')); k,p,v=min(dd[d0],key=lambda z:abs(np.log(z[0]/S)))
    if abs(np.log(k/S))>.12: continue
    E=at(ex); pay=max(E-k,0) if c=='C' else max(k-E,0); prem=p*S; cost=prem*1.05+min(.0003*S,.125*prem); rows.append(dict(ex=ex,d0=d0,c=c,n=n,k=k/S,prem=prem/S,back=pay/cost,trend=on.asof(T(d0))>.02,pay=pay/S,cost=cost/S))
A=pd.DataFrame(rows); O={}
for c in 'CP':
    for nm,m in(('all',A.c==c),('trend on',(A.c==c)&A.trend),('2022 on',(A.c==c)&(A.ex>='2022')),('trend on, 2022 on',(A.c==c)&A.trend&(A.ex>='2022'))):
        q=A[m]; O[f"{'calls' if c=='C' else 'puts'}, {nm}"]=dict(n=len(q),strike_to_price=q.k.mean(),price=q.prem.mean(),paid_back_per_dollar=q.back.mean(),se=q.back.std()/len(q)**.5,share_that_paid=float((q.back>1).mean()))
# T-bills + calls: one line per month end (last Friday); spend the month's interest plus the budget, only when trend is on; option marked at close by intrinsic + time value scaled by root of time left (own model)
C=A[(A.c=='C')&(A.n>=18)].sort_values('ex').drop_duplicates('ex'); C=C[C.ex.dt.day>=22]; C=C[C.ex>='2020']; days=pd.date_range('2020-01-01',END); daypx=pd.Series([at(t+pd.Timedelta('24h')) for t in days],days)
from scipy.stats import norm
def bs(S,k,s,t): 
    if t<=0: return max(S-k,0)
    a=(np.log(S/k)+s*s*t/2)/(s*t**.5); return S*norm.cdf(a)-k*norm.cdf(a-s*t**.5)
def book(b,only=True):
    eq=np.zeros(len(days)); cash=1.; q=0; j=0; L=list(C.itertuples()); cur=None; last=days[0]
    for i,d in enumerate(days):
        cash*=1+BL[d]
        if cur is not None and d>=cur.ex.normalize(): cash+=u*max(at(cur.ex)-K0,0); cur=None
        if cur is None:
            for z in L:
                if T(z.d0)==d and (z.trend or not only):
                    S=at(d+pd.Timedelta('12h')); K0=z.k*S; spend=cash*(b+max(BL[d],0)*30); u=spend/(z.cost*S); cash-=spend; cur=z
                    lo,hi=.05,3.; 
                    for _ in range(40):
                        m=(lo+hi)/2; lo,hi=(m,hi) if bs(S,K0,m,z.n/365)<z.prem*S else (lo,m)
                    iv=lo; break
        eq[i]=cash+(0 if cur is None else u*bs(daypx[d],K0,iv,max((cur.ex-d-pd.Timedelta('24h')).total_seconds()/86400/365,0)))
    x=pd.Series(eq,days); return x.pct_change().fillna(x.iloc[0]-1),x.min()
for b in(0,.001,.0025,.005,.01):
    x,m=book(b); O[f'T-bills, calls for interest + {100*b:g}% a month, trend on']={**stats(x),'since2022':stats(x['2022':]),'lowest_value_against_start':round(100*(m-1),2),'worst_day':round(100*x.min(),2)}; x.to_csv(f'/home/user/w/run/r3/portfolio/floor_{b}.csv')
# what participation the interest buys: share of the coin's rise with a floor of 1% a year
p=A[(A.c=='C')&(A.k.sub(1).abs()<.03)].prem.mean(); O['near the money 3-week call, price in % of coin']=100*p
f=lambda x:json.loads(json.dumps(x,default=float),parse_float=lambda v:round(float(v),3)); json.dump(f(O),open('../out/floor.json','w'),indent=1)
for k,v in f(O).items(): print(k,v)
A.to_csv('/home/user/w/run/r3/portfolio/options.csv')
