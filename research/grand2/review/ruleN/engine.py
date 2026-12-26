"""Own rebuild of rule N from the raw tape. usage: engine.py seen|all -> fills_{x}.parquet, hours_{x}.parquet"""
import pandas as pd,numpy as np,glob,re,json,sys,time
from numba import njit
TH='/home/user/w/data/r2/predmarkets/';MY='/home/user/w/data/r2/review_r3/';RUN='/home/user/w/run/r2/review_n/'
SER=json.load(open(TH+'series.json'));MON='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
RX=re.compile(r'-(2\d)('+'|'.join(MON)+r')(\d\d)')
def cat(t):
    s=t.split('-')[0];b=re.sub('^KX','',s)
    if re.match('NASDAQ100|INX',b): return 'Financials'
    if re.match('BTC|ETH|SOL|XRP|DOGE',b): return 'Crypto'
    for k in(s,'KX'+s,b):
        if k in SER: return SER[k][0]
    return 'Unknown'
def nameday(t):
    m=RX.search(t)
    if not m: return -1
    try: return int(pd.Timestamp(2000+int(m[1]),MON.index(m[2])+1,int(m[3])).timestamp())
    except ValueError: return -1
def load(which):
    fs=[(f,'p') for f in sorted(glob.glob(TH+'trades/*.parquet'))]+([(f,'yes') for f in sorted(glob.glob(MY+'trades/*.parquet'))] if which=='all' else [])
    names={};out=[];cen={'names':0,'fincoin':0,'noday':0}
    for f,pc in fs:
        t=pd.read_parquet(f,columns=['ticker','ts',pc,'n','side','block'])
        c=t.ticker.cat.categories if hasattr(t.ticker,'cat') else None
        code=np.empty(len(c),'i8')
        for i,x in enumerate(c):
            if x not in names:
                cen['names']+=1
                if cat(x) in('Financials','Crypto'): names[x]=-1;cen['fincoin']+=1
                elif not(0<nameday(x)<1751328000): names[x]=-1;cen['noday']+=1
                else: names[x]=cen.setdefault('k',0);cen['k']+=1
            code[i]=names[x]
        g=code[t.ticker.cat.codes.values];k=(g>=0)&~t.block.values&(t.n.values>0)&(t[pc].values>0)&(t[pc].values<100)
        t=t[k];out.append((g[k].astype('i4'),t.ts.dt.tz_localize(None).values.astype('datetime64[us]').astype('i8')/1e6,t[pc].values.astype('f8'),t.n.values.astype('f8'),(t.side=='yes').values))
        out[-1]=tuple(a[::-1] for a in out[-1])          # files run newest first; keep print order inside one instant
    g,ts,p,n,y=[np.concatenate(a) for a in zip(*out)];o=np.lexsort((np.arange(len(g)),ts,g))
    inv=[None]*cen.get('k',0)
    for x,i in names.items():
        if i>=0: inv[i]=x
    print(which,cen,'trades',len(g),flush=True);return np.array(inv,dtype=object),g[o],ts[o],p[o],n[o],y[o]
@njit
def run(g,ts,p,n,y,nd,LASTH,MA,NORD,LB):
    N=len(g);F=[];H=[];i=0
    while i<N:
        j=i
        while j<N and g[j]==g[i]: j+=1
        end=nd[g[i]]+LASTH*3600.                        # bid lives until this moment
        h=np.floor(ts[i]/3600)*3600+3600;k=i;oc=np.empty(j-i);no=0
        while h+3600<=end+1e-6:
            while k<j and ts[k]<h:                       # trades known before the hour
                if k>i and y[k]==y[k-1] and ts[k]-ts[k-1]<=1.: oc[no-1]=p[k]
                else: oc[no]=p[k];no+=1
                k+=1
            if ts[k-1]<h-LB*3600:
                if k>=j: break
                h=np.floor(ts[k]/3600)*3600+3600;continue
            med=np.median(oc[max(0,no-NORD):no]);last=p[k-1];fair=min(100-med,100-last);bid=np.floor(fair-MA+1e-9)
            if bid>=1:
                H.append((float(g[i]),h,bid,fair))
                q=k;f=-1
                while q<j and ts[q]<h+3600:
                    if ts[q]>=h+1 and y[q] and 100-p[q]<bid-1e-9:
                        f=q;break
                    q+=1
                if f>=0:
                    t0=ts[f];v1=0.;vh=0.;vo=0.;vf=n[f];px=p[f];r15=1e9;r60=1e9;r1=1e9;q=f;z=f-1
                    while z>i and y[z] and ts[z+1]-ts[z]<=1.: z-=1
                    pre=p[z] if z>=i else last;prets=ts[z];lat=t0;vex=0.;inst=0.
                    while q<j and ts[q]<t0+3600:
                        if y[q] and 100-p[q]<bid-1e-9:
                            if ts[q]<h+3600: vh+=n[q]
                            if ts[q]<t0+60 and ts[q]<h+3600: v1+=n[q]
                            if ts[q]==t0: inst+=n[q]
                            if ts[q]<=t0+1.: vo+=n[q]
                        if y[q] and ts[q]<h+3600 and abs(100-p[q]-bid)<1e-9: vex+=n[q]
                        if ts[q]<t0+60: r1=min(r1,p[q])
                        if ts[q]<t0+900: r15=min(r15,p[q])
                        r60=min(r60,p[q]);q+=1
                    va=0.;q=f
                    while q<j: 
                        if y[q] and 100-p[q]<bid-1e-9: va+=n[q]
                        q+=1
                    F.append((float(g[i]),h,t0,bid,fair,last,px,v1,vh,vo,vf,inst,vex,r15,r60,va,r1,pre,prets,ts[k-1]))
            h+=3600
        i=j
    return np.array(F),np.array(H)
FC='g h t0 bid fair last px v1 vh vo vf inst vex r15 r60 va r1 pre prets known'.split()
def mk():
    m=pd.concat([pd.read_parquet(f,columns=['ticker','event','result','value','open','close']) for f in sorted(glob.glob(TH+'markets/*'))+sorted(glob.glob(MY+'markets/*'))]).drop_duplicates('ticker')
    m['close']=pd.to_datetime(m.close,format='ISO8601',utc=True).dt.tz_localize(None);m['open']=pd.to_datetime(m.open,format='ISO8601',utc=True).dt.tz_localize(None);assert (m.close<'2025-07-01').all();return m
def table(F,inv,nd):
    f=pd.DataFrame(F,columns=FC);f['ticker']=inv[f.g.astype(int)];f['nday']=pd.to_datetime(nd[f.g.astype(int)],unit='s');f['t']=pd.to_datetime(f.t0,unit='s');f['hh']=pd.to_datetime(f.h,unit='s')
    f=f.merge(mk(),on='ticker',how='left');f['cat']=f.ticker.map(cat);f['series']=f.ticker.str.split('-').str[0].str.replace('^KX','',regex=True)
    v=pd.to_numeric(f.value,errors='coerce').where(lambda x:x.notna(),f.result.map({'yes':1.,'no':0.}));f['v']=v
    b=f.bid/100;f['fee']=np.where(f.t>='2025-04-01',1.75*b*(1-b),0);f['pnl']=(1-v)*100-f.bid-f.fee;return f
WK=[pd.Timestamp(w) for w in '2025-01-20 2025-02-03 2025-02-17 2025-03-03 2025-03-17 2025-03-31 2025-04-14 2025-04-28 2025-05-12 2025-05-26 2025-06-09 2025-06-23'.split()]
def fresh(t): return t.dt.normalize().sub(pd.to_timedelta(t.dt.weekday,unit='D')).isin(WK)
def cl(x,g,w=None):
    x=np.asarray(x,float);w=np.ones(len(x)) if w is None else np.asarray(w,float);m=(x*w).sum()/w.sum();s=np.bincount(pd.factorize(pd.Series(g).astype(str))[0],(x-m)*w);k=len(s)
    return m,np.sqrt((s**2).sum()*k/max(k-1,1))/w.sum()
def line(r,lab,sz=None):
    r=r[r.v.notna()];s=np.minimum(100,r.v1/2) if sz is None else sz.loc[r.index];d=r.close.dt.date
    if len(r)<3: return print(lab,len(r))
    a=max(cl(r.pnl,d),cl(r.pnl,r.event),key=lambda z:z[1]);b=max(cl(r.pnl,d,s),cl(r.pnl,r.event,s),key=lambda z:z[1])
    print(f"{lab:34s} n {len(r):5d} ev {r.event.nunique():4d} eq {a[0]:6.2f} ({a[1]:.2f}) size {b[0]:6.2f} ({b[1]:.2f}) $ {(s*r.pnl).sum()/100:7.0f} contracts {s.sum():.0f}")
if __name__=='__main__':
    w=sys.argv[1];T=time.time();inv,g,ts,p,n,y=load(w);nd=np.array([nameday(x) for x in inv],'f8')
    np.savez(RUN+f'tape_{w}.npz',g=g,ts=ts,p=p,n=n,y=y,nd=nd);pd.Series(inv).to_frame('t').to_parquet(RUN+f'inv_{w}.parquet')
    F,H=run(g,ts,p,n,y,nd,18,40.,5,24.);f=table(F,inv,nd);f.to_parquet(RUN+f'fills_{w}.parquet')
    pd.DataFrame(H,columns=['g','h','bid','fair']).to_parquet(RUN+f'hours_{w}.parquet')
    print('fills',len(f),'without outcome',f.v.isna().sum(),'hours',len(H),round(time.time()-T),'s')
    k=f[f.v.notna()]
    if w=='seen':
        line(k[k.close<'2024-07-01'],'to June 2024');line(k[(k.close>='2024-07-01')&(k.close<'2025-01-01')],'Jul-Dec 2024');line(k[k.close>='2025-01-01'],'Jan-Jun 2025 seen weeks')
    else: line(k[fresh(k.t)],'12 weeks')
