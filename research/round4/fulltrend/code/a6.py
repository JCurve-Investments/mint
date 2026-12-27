"""Own rebuild of crash orders form C on 30 days (fills, minute marks) and the hourly path of all parts together."""
from base4 import *; from base4 import _pl,_raw; import io,zipfile,urllib.request; O={}
U=json.load(open(ND+'m1_universe.json')); ld=lambda s,d:(np.load(f'{ND}m1/{s}_{d}.npy') if os.path.exists(f'{ND}m1/{s}_{d}.npy') else np.full((1440,5),np.nan,'f4'))
@njit(cache=True)
def sim(o,h,l,c,v,cf,ref_ok,br,sd,dep,full,w,cap,a,b):
    """orders of one depth; minute by minute; returns mark path (share of the account), fills"""
    n,T=c.shape; pos=np.zeros(n); e=np.zeros(n); rf=np.zeros(n); t0=np.zeros(n,np.int64); hit=np.zeros(n,np.bool_); prev=np.zeros(n,np.bool_); mark=np.zeros(T); real=0.; F=[]; used=0.; freeat=np.zeros(T+400)
    for t in range(a,T):
        used-=freeat[t]
        for i in range(n):                                         # exits at the open
            if pos[i]>0 and np.isfinite(o[i,t]) and (hit[i] or t-t0[i]-1>=240): y=o[i,t]/e[i]-1-pos[i]-.0025+0.; real+=w*(o[i,t]/e[i]-1-.0025); F.append((i,t0[i],t,e[i],o[i,t]/e[i]-1-.0025)); pos[i]=0; freeat[t+1]+=w
        if t<b and br[t-2]>=.25:
            j=((t-1)//5)*5-1; near=np.full(n,-1e9); P=np.zeros(n); live=np.zeros(n,np.bool_)
            for i in range(n):
                if pos[i]>0 or not np.isfinite(c[i,j]) or not ref_ok[i,t-2]: continue
                live[i]=True; P[i]=c[i,j]*(1-dep); near[i]=(P[i]/cf[i,t-2]-1)/max(sd[i,t-2],1e-6)
            N=int(np.floor((cap-used)/w+1e-6)); r=np.argsort(-near)
            for k in range(min(N,n)):
                i=r[k]
                if not live[i]: break
                if np.isfinite(c[i,t]) and np.isfinite(c[i,t-1]) and l[i,t]<P[i]*.999:
                    fr=((t-1)%5==0) or not prev[i]; tk=fr and o[i,t]<P[i]; e[i]=o[i,t] if tk else P[i]; cst=.0025 if tk else .001; pos[i]=1; rf[i]=c[i,j]; t0[i]=t; hit[i]=False; used+=w; real-=w*cst
            prev[:]=live
        else: prev[:]=False
        m=0.
        for i in range(n):
            if pos[i]>0:
                m+=w*(cf[i,t]/e[i]-1)
                if t>t0[i] and np.isfinite(c[i,t]) and c[i,t]>=rf[i]: hit[i]=True
        mark[t]=real+m
        if t>b and used<1e-9: mark[t:]=mark[t]; break
    return mark,F
rows=[]; HM={}
for d,S in U.items():
    D=pd.Timestamp(d); X=np.stack([np.concatenate([ld(s,str((D+pd.Timedelta(days=k)).date())) for k in(-1,0,1)]) for s in S]).astype(float); o,h,l,c,v=[X[:,:,k] for k in range(5)]; cf=pd.DataFrame(c.T).ffill().bfill().values.T; T=c.shape[1]
    x=np.full_like(c,np.nan); x[:,15:]=c[:,15:]/c[:,:-15]-1; ok=np.isfinite(x); k=ok.sum(0); br=np.where(k>=5,((x<-.02)&ok).sum(0)/np.maximum(k,1),0.)
    r1=np.zeros_like(cf); r1[:,1:]=cf[:,1:]/cf[:,:-1]-1; sd=pd.DataFrame(r1.T).rolling(60).std().values.T; day=np.ones_like(cf)*0; day[:,1440:]=cf[:,1440:]/cf[:,:-1440]-1; vq=np.nan_to_num(v); cq=np.cumsum(vq,1); tr=np.zeros_like(cf,bool); tr[:,15:]=(cq[:,15:]-cq[:,:-15])>0; good=(day>=-.4)&tr&np.isfinite(sd)
    m8,f8=sim(o,h,l,c,v,cf,good,br,np.nan_to_num(sd,nan=1.),.08,True,.005,.05,1440,2880); m16,f16=sim(o,h,l,c,v,cf,good,br,np.nan_to_num(sd,nan=1.),.16,True,.005,.05,1440,2880); m=m8+m16; pk=np.minimum(m,0); y=[f[4] for f in f8+f16]
    old=100*float(_raw[d]); rows.append(dict(day=d,gate_minutes=int((br[1438:2878]>=.25).sum()),fills=len(y),net_a_fill=100*float(np.mean(y)) if y else 0.,result=100*m[-1],old=old,worst_mark=100*float(m.min())))
    HM[d]=np.minimum.reduceat(m[1440:],np.arange(0,2880,60))
Q=pd.DataFrame(rows); print(Q.round(2).to_string()); Q['added']=Q.day.isin(['2024-03-05','2022-11-08','2024-04-12','2024-04-13','2024-12-09','2022-05-11','2020-12-23']); Q0=Q[~Q.added]; O['rebuild, the 30 registered days']=dict(sum_mine=Q0.result.sum(),sum_old=Q0.old.sum(),link=float(Q0.result.corr(Q0.old)),within_005=int(((Q0.result-Q0.old).abs()<.05).sum())); O['rebuild against the old daily series']=dict(days=len(Q),sum_mine=Q.result.sum(),sum_old=Q.old.sum(),link=float(Q.result.corr(Q.old)),fills=int(Q.fills.sum()),worst_mark=Q.worst_mark.min()); Q.to_csv(OUT4+'crash_days.csv',index=False,float_format='%.3f'); print(O)
# gold token by the hour
f=ND+'paxg1h.csv'
if not os.path.exists(f):
    L=[]
    for mth in pd.period_range('2020-08','2025-06',freq='M'):
        try: b=urllib.request.urlopen(f'https://data.binance.vision/data/spot/monthly/klines/PAXGUSDT/1h/PAXGUSDT-1h-{mth}.zip',timeout=60).read()
        except Exception as e: print(mth,e); continue
        z=zipfile.ZipFile(io.BytesIO(b)); a=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1,2,3,4]); a=a[pd.to_numeric(a[0],errors='coerce').notna()].astype(float); a[0]=pd.to_datetime(np.where(a[0]>1e14,a[0]/1e3,a[0]),unit='ms'); L.append(a)
    g=pd.concat(L); g.columns=['t','o','h','l','c']; g=g[g.t<END]; g.set_index('t').to_csv(f)
G=pd.read_csv(f,index_col=0,parse_dates=True); assert G.index.max()<END; G.index=G.index.floor('h'); G=G[~G.index.duplicated()]
y_=pd.read_parquet(f'{RAW}/tech1/yahoo.parquet',columns=['date','m','l','c']); y_=y_[y_.m=='GC=F']; y_.index=pd.to_datetime(y_.date.values); y_=y_[y_.index<END]; glw=(y_.l/y_.c.shift(1)-1).clip(upper=0,lower=-.12)
M=world(.03)
def path(name,w,wg=None,a=A,z=Z,fund=None,**kw):
    m=fund or M; R,h=go(m,w,wg,hours=True,**kw); h=h[a:z+' 23:00']; pc=pd.Series(m.h1[0][:-1],pd.date_range(m.days[0],periods=24*m.n,freq='h')); lo=pd.Series(m.h1[2],pc.index).reindex(h.index); hi=pd.Series(m.h1[1],pc.index).reindex(h.index); pc=pc.reindex(h.index); net=h.coins_ex+h.coins_keep+h.contract; dy=h.index.floor('D'); ses=np.isin(dy,m.days[m.dec])
    btc=np.minimum(net*(lo/pc-1),net*(hi/pc-1)); base=G.o.reindex(h.index).groupby(dy).transform('first'); gg=(G.l.reindex(h.index)/base-1).where(ses,0.).clip(upper=0,lower=-.12); have=gg.notna(); low_h=btc.groupby(dy).transform('min')==btc; gd=pd.Series(glw.reindex(dy).fillna(0).values,h.index)*(low_h); gg=gg.where(have,gd).fillna(0.)
    cr=pd.Series(0.,h.index); sc=(h.crash/.10)
    for d,x in HM.items(): i=pd.date_range(d,periods=48,freq='h').intersection(h.index); cr[i]=np.minimum(cr[i],x[:len(i)])
    oth=(KC!=0)&~KC.index.isin(pd.to_datetime(list(HM))); oth=set(KC.index[oth]); wm=min(Q.worst_mark.min()/100,-.023); cr=cr.where(~(pd.Series(dy.isin(oth),h.index)&low_h),wm); cr=(cr*sc) if kw.get('crash',.1)>0 else cr*0
    E=h.E; pk=E.cummax(); q1=E*(1+btc); q2=E*(1+btc+h.gold*gg); q3=E*(1+btc+h.gold*gg+cr); f=lambda q:100*float((1-q/pk).max()); at=(1-q3/pk).idxmax(); dl=(q3.groupby(dy).min()/E.groupby(dy).first()-1)
    return dict(closes=100*float(mdd(ret(R)[a:z])),hourly_marks=f(E),bitcoin_low=f(q1),with_gold=f(q2),with_crash_orders=f(q3),when=str(at),worst_inside_day=-100*float(dl.min()),worst_inside_day_when=str(dl.idxmin().date()),old_ceiling=None)
w0,w2=W(M,ma=False),W(M)
O['inside the day']={'corrected candidate':path('c',w2),'without crash orders':path('c',w2,crash=0.),'without rule and crash orders':path('c',w0,crash=0.),'without rule':path('c',w0),'corrected candidate since Oct 2015':path('c',w2,a=LG,z='2025-06-30')}
[print(k,clean(v)) for k,v in O['inside the day'].items()]; save4('a6_inside',O)
