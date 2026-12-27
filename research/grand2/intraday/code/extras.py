"""Best combined score against cost by year; pause rule; planted effect through the whole portfolio engine."""
from adapt import *
R={}
rows=[]
for m in months('2020-09','2025-06'):
    d=get(m);s=np.where(d['ok'],np.nan_to_num(d['X'])@wts(m,8),np.nan);z=xrank(s,d['ok']);K=len(z)
    for q,n in((.1,'top tenth'),(.03,'top 3%')):
        w=neutral(np.where(z>=.5-q,1.,np.where(z<=-.5+q,-1.,np.nan)),d['beta'])
        for h in(1,4,8,24,72):
            k=np.arange(0,K-h);e=(w[k]*fwd(d,h,k)).sum(1)*1e4;rows.append((m[:4],m,n,h,e.mean()))
x=pd.DataFrame(rows,columns=['y','m','set','hours','bp']);g=x.groupby(['set','y','hours']).bp.agg(['mean',lambda v:v.std()/len(v)**.5]).round(1);g.columns=['bp','se'];t=g.reset_index()
print(t.assign(v=t.bp.astype(str)+' ('+t.se.astype(str)+')').pivot(index=['set','y'],columns='hours',values='v').to_string());R['combined score, gross bp per unit by holding hours']=t.to_dict('records')
o=mrun(months('2021-01','2025-06'),atgt(24,12,.3,None,'rank',0),band=1.);mo=o.n.groupby(o.index.strftime('%Y-%m')).sum();on=mo.rolling(3).sum().shift(1)>0
R['pause rule: months on in 2024-25']=[m for m in mo.index[on] if m>='2024'];R['pause rule: sum % 2024-01..2025-06']=float(mo[(mo.index>='2024')&on].sum()*100);R['monthly net %']=(mo*100).round(2).to_dict()
# planted: 2 bp an hour x rank score on top of real returns with a random score
def score(m): return np.random.default_rng(int(m.replace('-',''))).normal(size=get(m)['ok'].shape)
def tg(m,d):
    s=score(m);c=np.zeros_like(s);c[0]=s[0]
    for k in range(1,len(s)): c[k]=.97*c[k-1]+.243*s[k]
    d['_z']=xrank(c,d['ok']);return weights(d,c)
ms=months('2022-01','2022-12');a=run(ms,tg,band=1.)
for m in ms: d=get(m);d['ret']=d['ret']+4e-4*np.nan_to_num(d['_z']).astype('f4');d['retp']=d['retp']+4e-4*np.nan_to_num(d['_z']).astype('f4')
b,W=run(ms,tg,band=1.,keep=True);exp=np.mean([ (H*4e-4*np.nan_to_num(get(m)['_z'])).sum(1).mean() for m,H in W])
R['planted through the engine: found, expected (% a year)']=[float((b.g.mean()-a.g.mean())*876000),float(exp*876000)]
R['planted: without it net and cost only']=[stat(a),float(-a.c.mean()*876000)]
print(json.dumps({k:v for k,v in R.items() if 'combined' not in k},indent=1,default=str));json.dump(R,open(OUT+'extras.json','w'),indent=1,default=str)
