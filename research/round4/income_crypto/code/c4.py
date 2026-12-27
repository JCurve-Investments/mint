from c23 import *
from c4n import T_ as U,d as Hd
import time
from hlp import post
X=O+'hl_funding.parquet';K=U.index[U.h0.notna()]
if not os.path.exists(X):
    R_=[]
    for s in K:
        a=int((U.h0[s]+pd.Timedelta(days=2)).value/1e6);z=min(int((U.h0[s]+pd.Timedelta(days=32)).value/1e6),1751327999000)
        while a<z:
            for t in range(8):
                try: j=post(dict(type='fundingHistory',coin=s,startTime=a,endTime=z));break
                except Exception: time.sleep(5+5*t);j=[]
            if not j: break
            R_+=[(s,x['time'],float(x['fundingRate'])) for x in j];a=j[-1]['time']+1;time.sleep(1.)
    q=pd.DataFrame(R_,columns=['s','t','f']);q=q[q.t<1751328000000];q.to_parquet(X)
fh=pd.read_parquet(X);assert fh.t.max()<1751328000000;fh['date']=pd.to_datetime(fh.t-60000,unit='ms').dt.floor('D');fh=fh.groupby(['s','date']).f.sum()
def go(kind,**k):
    T_=[]
    for s in U.index[U.kind==kind] if kind!='all' else U.index:
        if s=='BTC': continue
        x=Hd[Hd.s==s].set_index('date');r=path(s,U.h0[s],px=x.c,hi=x.h,fu_=fh.get(s,pd.Series(dtype=float)),**(dict(stop=2.)|k))
        if r is not None: T_.append(dict(s=s,d0=U.h0[s],m=str(U.h0[s])[:7],net=r.sum(),coin=0,fund=0,btc=0,usd=(x.v*x.c)[U.h0[s]+pd.Timedelta(days=2):][:28].median()))
    return pd.DataFrame(T_)
if __name__=='__main__':
    R={};print(U.kind.value_counts().to_dict())
    for nm,kd,k in(('T5b','new here',{}),('T5b double cost','new here',dict(cost=.003,cb=.001)),('T5b old-coin basket','new here',dict(hedge='alt')),('T5b no stop','new here',dict(stop=None)),('control old coins','old',{}),('control, basket','old',dict(hedge='alt')),('in between','middle',{}),('same event','same event',{})):
        t=go(kd,**k);r={x:y for x,y in cl(t).items() if x in('n','months','net','se','p','median','won','worst')};r['median_usd_day']=float(t.usd.median());R[nm]=r;sh(nm,r)
        if nm=='T5b': t.to_csv(O+'t5b.csv');print(t.sort_values('net')[['s','d0','net','usd']].iloc[[0,1,2,3,-3,-2,-1]].to_string())
    json.dump(clean(R),open(OUT+'t5b.json','w'),indent=1,default=float)
