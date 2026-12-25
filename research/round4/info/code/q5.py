"""Question 5: exchange inflow in old and new trends, Bitcoin and Ether. Revised values, so a ceiling. usage: q5.py"""
from com import *
import urllib.request
O={}
def cm(a):
    f=RUN+f'cm_{a}.json'
    if not os.path.exists(f):
        R=[];u=f'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={a}&metrics=FlowInExNtv,FlowOutExNtv,SplyExNtv,PriceUSD&frequency=1d&page_size=10000&end_time=2025-06-30'
        while u: j=json.loads(urllib.request.urlopen(u,timeout=90).read());R+=j['data'];u=j.get('next_page_url')
        json.dump(R,open(f,'w'))
    d=pd.DataFrame(json.load(open(f)));d.index=pd.to_datetime(d.time).dt.tz_localize(None).dt.normalize();d=d[['FlowInExNtv','FlowOutExNtv','SplyExNtv','PriceUSD']].astype(float);assert d.index.max()<pd.Timestamp('2025-07-01');return d
ex=pd.read_csv('/tmp/e8/raw/exflow.csv');ex.index=pd.to_datetime(ex.time);b=cm('btc');i=ex.index.tz_localize(None).normalize();j=b.reindex(i);d=(j.FlowInExNtv/ex.FlowInExNtv.values-1).abs();O['copy of 24 Dec against today']=dict(days=len(d),changed=int((d>1e-6).sum()));print(O)
F=[]
for a,s in(('btc','2012-01-01'),('eth','2016-01-01')):
    d=cm(a);p=np.log(d.PriceUSD);sd=p.diff().rolling(30,min_periods=20).std();on=(p>p.shift(30));age=on.groupby((~on).cumsum()).cumsum();n7=(d.FlowInExNtv-d.FlowOutExNtv).rolling(7).sum()/d.SplyExNtv.shift(7);z=((n7-n7.rolling(365,min_periods=180).mean())/n7.rolling(365,min_periods=180).std()).clip(-4,4);g7=(d.FlowInExNtv.rolling(7).sum()/d.SplyExNtv.shift(7));zg=((g7-g7.rolling(365,min_periods=180).mean())/g7.rolling(365,min_periods=180).std()).clip(-4,4)
    for h in(7,21): d[f'y{h}']=((p.shift(-h-1)-p.shift(-1))/sd/h**.5).clip(-4,4)
    d['y7_now']=((p.shift(-7)-p)/sd/7**.5).clip(-4,4);mn=p[::-1].rolling(7).min()[::-1].shift(-1);d['big']=((mn-p)<-2*sd*7**.5).astype(float)
    x=d.assign(z=z,zg=zg,on=on,old=(age>30).astype(float),r7=(p-p.shift(7))/sd/7**.5,sdr=np.log(sd/sd.rolling(365,min_periods=180).mean()),mom=(p-p.shift(30))/sd/30**.5,a=a)[s:];F.append(x[x.on&x.z.notna()&(age>0)])
x=pd.concat(F);x['blk']=x.a+((x.index-pd.Timestamp('2010-01-01')).days//28).astype(str)
def run(y,z,q,tag):
    X=np.c_[q[z]*q.old,q[z],q.old,q.r7,q.sdr,q.mom,(q.a=='eth')];b,s,t,n,g=cl(X.astype(float),q[y].values,q.blk.values);b2,s2,_,_,_=cl(np.c_[q[z]*(1-q.old),q[z]*q.old,q.old,q.r7,q.sdr,q.mom,(q.a=='eth')].astype(float),q[y].values,q.blk.values);O[tag]=dict(old_less_new=b[0],err=s[0],t=t[0],new=b2[0],new_err=s2[0],old=b2[1],old_err=s2[1],days=n,blocks=g);print(tag,{k:round(float(v),3) for k,v in O[tag].items()})
run('y7','z',x,'main');run('y7_now','z',x,'no delay');run('y21','z',x,'21 days');run('y7','zg',x,'gross inflow');run('big','z',x,'big loss in 7 days')
for a in('btc','eth'): run('y7','z',x[x.a==a],a)
run('y7','z',x[x.index<'2015-10-01'],'before MINT\'s own years');run('y7','z',x[x.index>='2020'],'2020 on')
rs=np.random.default_rng(0);o=[];keep=dict(O)
for k in rs.integers(200,2000,60):
    q=x.copy();q['z']=np.concatenate([np.roll(g.z.values,k) for _,g in x.groupby('a',sort=False)]);X=np.c_[q.z*q.old,q.z,q.old,q.r7,q.sdr,q.mom,(q.a=='eth')];o.append(cl(X.astype(float),q.y7.values,q.blk.values)[2][0])
O['moved clue: spread of t']=float(np.std(o));O['p']=2*sf(abs(O['main']['t']));O['p_one_sided_old_worse']=sf(-O['main']['t'])
# money: half size in old trends when z>1
w=np.where((x.old>0)&(x.z>1),.5,1.);r=x.y7;O['money: share of days cut, pay per day there, elsewhere']=[float((w<1).mean()),float(r[w<1].mean()),float(r[w==1].mean())];print(O['moved clue: spread of t'],O['p'],O['money: share of days cut, pay per day there, elsewhere']);save('q5.json',O)
