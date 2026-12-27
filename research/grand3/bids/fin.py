"""B3: rule N on Kalshi Financials events of July 2024 to June 2025 that no team has opened. usage: fin.py count | fetch | look"""
import sys,glob,json,time,os,numpy as np,pandas as pd,urllib.request,urllib.error
import eng;R=eng.R;RUN=eng.MY;OUT='/home/user/w/data/r3/bids/fin_markets.parquet'
def tape():
    f0=RUN+'fin.npz'
    if os.path.exists(f0): z=np.load(f0,allow_pickle=True);return [z[c] for c in('g','ts','p','n','y','nd')],z['inv']
    names={};inv=[];out=[]
    for f,pc in [(f,'p') for f in sorted(glob.glob(R.TH+'trades/*.parquet')) if os.path.basename(f)>='2024-06-20']+[(f,'yes') for f in sorted(glob.glob(R.MY+'trades/*.parquet'))]:
        t=pd.read_parquet(f,columns=['ticker','ts',pc,'n','side','block']);c=t.ticker.cat.categories;code=np.empty(len(c),'i8')
        for i,x in enumerate(c):
            if x not in names:
                if R.cat(x)=='Financials' and 1719792000<=R.nameday(x)<1751328000: names[x]=len(inv);inv.append(x)
                else: names[x]=-1
            code[i]=names[x]
        g=code[t.ticker.cat.codes.values];k=(g>=0)&~t.block.values&(t.n.values>0)&(t[pc].values>0)&(t[pc].values<100);t=t[k]
        out.append(tuple(a[::-1] for a in(g[k].astype('i4'),t.ts.dt.tz_localize(None).values.astype('datetime64[us]').astype('i8')/1e6,t[pc].values.astype('f8'),t.n.values.astype('f8'),(t.side=='yes').values)))
    g,ts,p,n,y=[np.concatenate(a) for a in zip(*out)];o=np.lexsort((np.arange(len(g)),ts,g));nd=np.array([R.nameday(x) for x in inv],'f8');np.savez(f0,g=g[o],ts=ts[o],p=p[o],n=n[o],y=y[o],nd=nd,inv=np.array(inv,dtype=object));return [g[o],ts[o],p[o],n[o],y[o],nd],np.array(inv,dtype=object)
T,inv=tape();F,nb=eng.run(*T,18,40.,5,24.,0.,False);f=pd.DataFrame(F,columns=eng.FC);f['ticker']=inv[f.g.astype(int)];f['event']=f.ticker.str.rsplit('-',n=1).str[0];known=set(eng.MK.event);f['new']=~f.event.isin(known)
if sys.argv[1]=='count': print('contracts',len(inv),'trades',len(T[0]),'bid hours',nb,'fills',len(f),'new',f.new.sum(),'events new',f[f.new].event.nunique());print(f[f.new].ticker.str.split('-').str[0].value_counts().head(12).to_dict())
if sys.argv[1]=='fetch':
    B='https://api.elections.kalshi.com/trade-api/v2';need=sorted(f[f.new].ticker.unique());rows=[]
    for i in range(0,len(need),50):
        for k in range(60):
            try: d=json.loads(urllib.request.urlopen(B+'/historical/markets?limit=1000&tickers='+','.join(need[i:i+50]),timeout=60).read());break
            except urllib.error.HTTPError as e: time.sleep(1.5)
        for m in d.get('markets') or []:
            if m['close_time']<'2025-07-01': rows.append({k:m.get(k) for k in('ticker','event_ticker','result','close_time')}|dict(value=m.get('settlement_value_dollars')))
        time.sleep(.5)
    pd.DataFrame(rows).to_parquet(OUT);print(len(need),len(rows))
if sys.argv[1]=='look':
    m=pd.read_parquet(OUT).set_index('ticker');q=f[f.new&f.ticker.isin(m.index)].copy();q['v']=pd.to_numeric(q.ticker.map(m.value),errors='coerce');q['v']=q.v.where(q.v.notna(),q.ticker.map(m.result).map({'yes':1.,'no':0.}));q=q[q.v.notna()]
    b=q.bid/100;q['fee']=np.where(q.t0>=1743465600,1.75*b*(1-b),0);q['pnl']=100*(1-q.v)-q.bid-q.fee;q['s']=np.minimum(100,q.vh/2);q['day']=pd.to_datetime(q.ticker.map(m.close_time)).dt.date;q['cls']='fin'
    o=pd.read_parquet(RUN+'mech_kalshi.parquet');o=o[o.t>='2024-07-01'];o['cls']='other';o['event']=o.event.astype(str);a,b=eng.two(q),eng.two(q,q.s);c,e=eng.two(o),eng.two(o,o.s);out=dict(n=len(q),events=int(q.event.nunique()),count=a,size=b,usd=float((q.s*q.pnl).sum()/100),other_count=c,other_size=e)
    A=pd.concat([q[['day','cls','pnl','s']],o[['day','cls','pnl','s']]]);D={k:x for k,x in A.groupby(A.day.astype(str))};u=list(D);rng=np.random.default_rng(2);g=lambda x:[(lambda z:(z.pnl*z.s).sum()/max(z.s.sum(),1e-9))(x[x.cls==k]) for k in('fin','other')];B=[]
    for _ in range(3000): z=g(pd.concat([D[u[i]] for i in rng.integers(0,len(u),len(u))]));B.append(z[0]-z[1])
    d=b[0]-e[0];out|=dict(diff_size=d,diff_se=float(np.std(B)),p=float(np.mean(np.array(B)>=0)),diff_count=a[0]-c[0],diff_count_se=float(np.hypot(a[1],c[1])));sb=(q.px-q.pre>20)&(q.px-q.r60>=20);out['snapback_share']=float(sb.mean());osb=(o.px-o.pre>20)&(o.px-o.r60>=20);out['snapback_share_other']=float(osb.mean());j=(q.px-q.pre);out['news_share']=float((100*q.v-q.pre).mean()/j.mean())
    json.dump(out,open('out/B3_fin.json','w'),indent=1,default=float);print(json.dumps(out,indent=1,default=float))
