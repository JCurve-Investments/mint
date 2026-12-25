"""Past as recorded: July 2024 to June 2025, the only 12 months in which every part exists. Dollars fixed at the start of the year, no haircut."""
from book import *
P=S['2024-07':'2025-06'];K=pd.read_csv(OUT+'crash_dollar_USDC_daily.csv',index_col=0,parse_dates=True).reindex(P.index).fillna(0);O={};Z=pd.read_csv(OUT+'thin_usdc_daily.csv',index_col=0,parse_dates=True).reindex(P.index).fillna(0)
def one(A,w,pot,ev,mix=False,parts=False):
    C=min(ev*A,5000);av=np.array([500,1000,1250,2000,2500,5000]);c=int(av[np.argmin(abs(av-C))]);t=P.trend_ex*.5+P.trend_fund*.5 if mix else P.trend_fund;a=int(min([10000,25000,100000,250000],key=lambda x:abs(np.log(x/A))))
    D=dict(trend=w*A*t,bills=(1-w-pot-ev)*A*P.bills,events=P[f'ev_{c}'] if C else 0*P.bills,crash=K[f'quote_C_{a}']/100*A*(pot/.1),thin=Z[f'shut_{int(100*pot)}_{int(A)}'] if pot else 0*P.bills);pn=sum(D.values());e=A+pn.cumsum();z=e-(P[f'held_{c}'] if C else 0)
    f=lambda x:round(100*float((1-x/np.maximum(np.maximum.accumulate(x),A)).max()),2);return dict(ret=round(100*pn.sum()/A,1),fall_at_cost=f(e.values),fall_at_zero=f(z.values),worst_day=round(100*float((pn/A).min()),2),months_up=int((pn.resample('MS').sum()>0).sum()),dollars={k:round(float(v.sum())) for k,v in D.items()})
for A in SZ:
    ev=.25 if A==5000 else .2 if A<=25000 else round(5000/A,3)
    for n,m in (('all venues',dict(w=.2 if A<=10000 else .3,pot=.1,ev=ev)),*([('SMALL2',dict(w=.2,pot=.1,ev=.1))] if A==10000 else []),('no prediction markets',dict(w=.3,pot=.1,ev=0)),('broker only',dict(w=.3,pot=0,ev=0)),('MINT + 200-day alone',dict(w=1.,pot=0,ev=0))): O[f'{int(A)} {n}']=dict(mix=m,**one(A,**m));print(int(A),n,O[f'{int(A)} {n}'])
k=pd.DataFrame(dict(trend=P.trend_fund,events=P.ev_2000,thin=Z.shut_10_10000,crash=K.quote_C_10000));O['links by day']=k.corr().round(2).to_dict();print(k.corr().round(2),'\n',k.resample('MS').sum().corr().round(2));json.dump(O,open(OUT+'past.json','w'),indent=1,default=float)
