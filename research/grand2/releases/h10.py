"""H10: amendment 4. One test on Bitstamp minutes, Fed days January 2013 to 16 August 2017."""
from design3 import *; import gzip
from scipy.stats import t as T
j=pd.read_csv(P+'fed/shocks_fed_jk_t.csv'); j['t']=pd.to_datetime(j.start).dt.tz_localize('America/New_York').dt.tz_convert('UTC'); F=j[(j.t>='2013-01-01')&(j.t<'2017-08-17')].reset_index(drop=True)
hi=int(pd.Timestamp('2017-09-01').timestamp()); lo=int(pd.Timestamp('2012-12-01').timestamp()); X=[]
for ch in pd.read_csv(P+'bs/bs.csv.gz',chunksize=500000,usecols=['timestamp','open','volume']):
    if ch.timestamp.iloc[0]>hi: break
    X.append(ch[(ch.timestamp>=lo)&(ch.timestamp<hi)])
X=pd.concat(X); o=X.open.values; ts=X.timestamp.values; assert (np.diff(ts)==60).all(); i=((F.t.astype('datetime64[s, UTC]').astype('int64').values-ts[0])//60).astype(int)
v=X.volume.values; g=np.sign(np.log(o[i+1]/o[i])); out={}
for h in (240,1440):
    r=1e4*np.log(o[i+1+h]/o[i+1]); x=(g*r)[g!=0]; m,s,n=cl(x,F.t[g!=0]); out[h]=dict(n=n,gross=m,se=s,net_11=m-11,net_60=m-60,p_net=float(1-T.cdf((m-11)/s,n-1)),hit=float((x>0).mean())); print(h,out[h],'all Fed days',len(F),'minute with trades',int((v[i]>0).sum()),'median first move bp',float(np.median(np.abs(1e4*np.log(o[i+1]/o[i])))))
json.dump(out,open('out/h10.json','w'),indent=0)
