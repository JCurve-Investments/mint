"""Hard version of the coin-pair rule and account fit, not registered: thin minutes out, gains capped, worse price; expected points after shrinking; exchange trouble on the three outage days."""
from report import *
r=get('b');r=r[r.lag==1].reset_index(drop=True);r['v']=net(r,'b');a=get('a');a=a[a.lag==1].reset_index(drop=True);a['v']=net(a,'a');O={}
for k,q,s in(('b',r,'2018-01-01'),('a',a,'2021-01-01')):
    O[k+' cap']=st(ser(q,q.v.clip(upper=.06)),s,txt=k+' gains above 6% cut to 6%');z=q[q.qv>=20000];O[k+' hard']=st(ser(z,z.v.clip(upper=.06)-.005),s,txt=k+' over $20,000, gain cap 6%, .5% worse price')
    rng=np.random.default_rng(2);z=z[(z.v<0)|(rng.random(len(z))>.3)];O[k+' hardest']=st(ser(z,z.v.clip(upper=.06)-.005),s,txt=k+' the same and 30% of winners missed')
    for d in('2020-03-12','2021-05-19','2022-05-12','2024-08-05','2025-02-03'):
        x=q[q.d==pd.Timestamp(d)];h=pd.to_datetime(x.ts,unit='ms').dt.strftime('%H:%M')
        if len(x): print('  ',k,d,'fills',len(x),'sum % of account',round(100*(x.w*x.v).sum(),2),'fills in busiest minute',h.value_counts().iloc[0],h.value_counts().index[0],'without busiest 3 minutes',round(100*(x.w*x.v)[~h.isin(h.value_counts().index[:3])].sum(),2))
    q=q.assign(mn=q.ts);c=q.groupby('ts').size();print('  ',k,'most fills in one minute',c.max(),'share of points from the 20 fullest minutes',round((q.w*q.v)[q.ts.isin(c.nlargest(20).index)].sum()/(q.w*q.v).sum(),2))
sb=ser(r,r.v);sa=ser(a,a.v)
for y in(2020,2021,2022,2023,2024,2025): print(y,round(100*sb[str(y)].sum(),2),round(100*sa[str(y)].sum(),2),end=' | ')
print('\nold study deep rule against b, day link',round(sb['2020-02-01':].corr(pd.read_csv('/home/user/w/r/research/grand2/forced/out/daily_deep_resting_found_late.csv',parse_dates=['date'],index_col='date').net),2),'a against b',round(sa['2021-05-01':].corr(sb),2))
json.dump(O,open(OUT+'hard.json','w'),indent=1,default=float)
