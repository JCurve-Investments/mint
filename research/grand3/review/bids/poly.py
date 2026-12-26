"""Own rule N on Polymarket from the words of the plan, then attacks. Bid for NO each full UTC hour while the market traded in the last 24 h:
fair = min(100-median of last five orders' last prices, 100-last); order = consecutive fills of one side within a second; bid = floor(fair-40) >= 1; last hour ends 18:00 UTC of the named day.
Fill: from one second into the hour, first YES buy above 100-bid. Paid to settlement."""
import pandas as pd,numpy as np,json,sys
from numba import njit
RUN='/home/user/w/run/r3/rev_bids/'
def load():
    m=pd.read_parquet(RUN+'m.parquet');t=pd.read_parquet(RUN+'tape.parquet');t=t[(t.yes>0)&(t.yes<100)&(t.n>0)].reset_index(drop=True);return m,t
@njit
def ruleN(g,ts,p,n,up,tx,tk,end,DIST,LAG,START,NORD):
    out=[];N=len(g);a=0
    while a<N:
        b=a
        while b<N and g[b]==g[a]: b+=1
        oe=np.empty(b-a,np.int64);k=0                    # index of the last fill of each order
        for i in range(a,b):
            if i>a and up[i]==up[i-1] and ts[i]-ts[i-1]<=1: oe[k-1]=i
            else: oe[k]=i;k+=1
        E=end[g[a]];H=(ts[a]//3600+1)*3600;x=a;nb=0
        while H+3600<=E:
            while x<b and ts[x]<H-LAG: x+=1
            if x==a or ts[x-1]<H-LAG-86400:
                if x>=b: break
                H+=3600;continue
            c=0;last5=np.empty(NORD);j=np.searchsorted(oe[:k],x-1)      # orders known by then; the running one ends at x-1
            u=j
            while u>=0 and c<NORD:
                last5[c]=p[min(oe[u],x-1)];c+=1;u-=1
            fair=min(100-np.median(last5[:c]),100-p[x-1]);bid=np.floor(fair-DIST+1e-9)
            if bid>=1:
                nb+=1;f=-1;i=x
                while i<b and ts[i]<H+3600:
                    if ts[i]>=H+START and up[i] and p[i]>100-bid+1e-9: f=i;break
                    i+=1
                if f>=0:
                    v0=0.;vh=0.;vt=0.;vw=0.;v5=0.;lo=1e9;hi=0.;i=f;ntx=0;ptx=0;worst=0.
                    while i<b and ts[i]<ts[f]+3600:
                        if up[i] and p[i]>100-bid+1e-9:
                            if ts[i]<H+3600: vh+=n[i]
                            if ts[i]<ts[f]+1:
                                v0+=n[i]
                                if tx[i]!=ptx: ntx+=1;ptx=tx[i]
                            if ts[i]<ts[f]+5: v5+=n[i]
                            if tx[i]==tx[f]: vt+=n[i];worst=max(worst,p[i])
                            if tk[i]==tk[f] and ts[i]<ts[f]+60: vw+=n[i]
                        lo=min(lo,p[i]);i+=1
                    out.append((g[a],H,ts[f],bid,fair,p[x-1],p[f],v0,vh,vt,vw,v5,lo,ntx,f,worst,ts[f]-ts[f-1] if f>a else 0.))
            H+=3600
        a=b
    return out
C='g h t0 bid fair last px v0 vh vt vw v5 lo ntx ix worst gap'.split()
def fills(m,t,DIST=40.,LAG=0,START=1,NORD=5):
    end=np.full(m.index.max()+1,-1,'i8');u=m[m.use];end[u.index]=u.nday.values.astype('datetime64[s]').astype('i8')+18*3600
    f=pd.DataFrame(ruleN(t.g.values.astype('i8'),t.ts.values.astype('datetime64[s]').astype('i8'),t.yes.values.astype('f8'),t.n.values.astype('f8'),t.up.values,t.tx.values,t.tk.values,end,float(DIST),LAG,START,NORD),columns=C)
    i=f.g.astype(int).values
    for c in('question','event','half','v','nday','settled','slug'): f[c]=m[c].reindex(i).values
    f['pnl']=100*(1-f.v)-f.bid;f['day']=f.nday.dt.strftime('%F');return f
def se(x,w,c):
    mu=(w*x).sum()/w.sum();q=pd.Series(w*(x-mu)).groupby(np.asarray(c)).sum();k=len(q);return mu,np.sqrt((q**2).sum()*k/max(1,k-1))/w.sum()
def st(f,s=None,x=None):
    x=f.pnl.values if x is None else np.asarray(x);w=np.ones(len(f)) if s is None else np.asarray(s,float)
    a,b=se(x,w,f.event),se(x,w,f.day);return round(a[0],1),round(max(a[1],b[1]),1)
def line(l,f,out=None,x=None):
    if len(f)<5: return
    cap=lambda v,K:np.minimum(K,.5*f[v]);r=dict(what=l,n=len(f),ev=f.event.nunique(),count=st(f,x=x),size=st(f,cap('vh',100),x),first100=st(f,cap('v0',100),x),first1000=st(f,cap('v0',1000),x),tx1000=st(f,cap('vt',1000),x),hour1000=st(f,cap('vh',1000),x),usd100=round((cap('v0',100)*(f.pnl if x is None else x)).sum()/100))
    print('%-38s'%l,{k:v for k,v in r.items() if k!='what'},flush=True)
    if out is not None: out.append(r)
if __name__=='__main__':
    m,t=load();f=fills(m,t);f.to_parquet(RUN+'f.parquet');R=[]
    a=pd.concat([pd.read_parquet(f'/home/user/w/run/r3/bids/poly_yn_{h}.parquet') for h in 'AB']);k=set(zip(a.question,a.t0));print('mine',len(f),'theirs',len(a),'same',len(k&set(zip(f.question,f.t0.astype(float)))))
    A=f[f.half==0];B=f[f.half==1];line('half A',A,R);line('half B',B,R);line('both',f,R)
    line('knowledge 60 s old, start 60 s in',fills(m,t,LAG=60,START=60),R);line('knowledge 15 min old',fills(m,t,LAG=900),R)
    line('one cent worse',f,R,f.pnl-1)
    d=t.iloc[f.ix.astype(int)].reset_index(drop=True);f['tk']=d.tk.values;f['mk']=d.mk.values
    line('taker = maker wallet',f[f.tk==f.mk],R);w=f.groupby('tk').g.transform('size');line('wallets seen once',f[w==1],R)
    one=f.sort_values('t0').drop_duplicates('event');line('first fill of an event only',one,R);line('first fill of a market only',f.sort_values('t0').drop_duplicates('g'),R)
    line('prints over 50 from last void',f[f.px-f['last']<=50],R);line('single transaction in the block',f[f.ntx==1],R);line('order sent back at 20+ in the hour',f[f.px-f.lo>=20],R);line('not back',f[f.px-f.lo<20],R)
    for q,r in f.groupby(pd.to_datetime(f.t0,unit='s').dt.to_period('Q')): line(str(q),r,R)
    x=(np.minimum(100,.5*f.v0)*f.pnl/100).groupby(f.event).sum().sort_values();print('best/worst events',x.tail(5).round().to_dict(),x.head(5).round().to_dict())
    json.dump(R,open('out/poly.json','w'),indent=1,default=float)
