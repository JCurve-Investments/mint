"""M2: dated contract against perpetual. Daily step at 01:00 UTC; signal at 01:00 (open of bar 01), trade at 02:00 open."""
import numpy as np,pandas as pd
P='/tmp/payers/'
def pivot(f,hour):
    f=f[(f.t%86400==hour*3600)]; return f.pivot_table(index=pd.to_datetime(f.t//86400*86400,unit='s'),columns='s',values='o')
def fund_cm():
    r=pd.read_parquet(P+'cmf.parquet'); p=pd.read_parquet(P+'cmp.parquet').drop_duplicates(['s','t']); p['x']=(p.o+p.c)/2; p['k']=p.t//28800; p['w']=(p.t%28800)//3600+1; p['xw']=p.x*p.w
    g=p.groupby(['s','k']).agg(xw=('xw','sum'),w=('w','sum'),n=('w','size')).reset_index(); g=g[g.n>=6]; q=g.xw/g.w; g['f']=q+np.clip(.0001-q,-.0005,.0005); g['t']=(g.k+1)*28800; r['t']=(r.t+1800)//3600*3600
    first=r.groupby('s').t.min(); g=g[g.t<g.s.map(first).fillna(1e12)]; return pd.concat([r[['t','f','s']],g[['t','f','s']]]).drop_duplicates(['s','t'])
def fday(F):   # payments after 02:00 of D to 02:00 of D+1, booked on D
    F=F.copy(); F['d']=pd.to_datetime((F.t-7300)//86400*86400,unit='s'); return F.pivot_table(index='d',columns='s',values='f',aggfunc='sum')
def load(k):
    f=pd.read_parquet(P+k+'.parquet'); f=f[f.v>0]; u=pd.read_parquet(P+'umf.parquet') if k=='um' else fund_cm(); u['t']=(u.t+1800)//3600*3600; p1,p2=pivot(f,1),pivot(f,2); i=pd.date_range(min(p1.index[0],p2.index[0]),'2025-06-30'); return p1.reindex(i),p2.reindex(i),fday(u)
def series(k,coin,lo=14,roll=7):
    """for each day: which dated contract is used, fixed rate at 01:00 (to expiry 08:00), log ratio at 02:00 today and tomorrow (same contract), funding of the day"""
    p1,p2,F=D[k]; perp=coin+('USDT' if k=='um' else 'USD_PERP'); pre=coin+('USDT_' if k=='um' else 'USD_'); Q=np.log(p2.div(p2[perp],axis=0)).ffill(limit=5); S=sorted(c for c in p1 if c.startswith(pre) and c[-6:].isdigit()); ex={c:pd.to_datetime('20'+c[-6:]) for c in S}; o=[]; cur=None
    for d in p2.index[:-1]:
        if cur is not None and ((ex[cur]-d).days<=roll or cur not in p1 or pd.isna(p1.at[d,cur])): cur=None
        if cur is None:
            q=[c for c in S if (ex[c]-d).days>=(lo if not o else 30) and not pd.isna(p1.at[d,c]) and not pd.isna(p2.at[d,c])]
            if not q: continue
            cur=min(q,key=lambda c:ex[c])
        n=d+pd.Timedelta(days=1); T=(ex[cur]-d).days+7/24
        try: a=Q.at[d,cur]; b=Q.at[n,cur]; s=np.log(p1.at[d,cur]/p1.at[d,perp])
        except KeyError: continue
        o.append((d,cur,T,s/T*365,a,b,F[perp].get(d,np.nan)))
    x=pd.DataFrame(o,columns='d c T fix a b f'.split()).set_index('d'); x['f']=x.f; x['A']=-(x.b-x.a)-x.f; return x.dropna(subset=['a','b','f'])
tb=pd.read_csv('/tmp/ext/dtb3.csv',parse_dates=['date']).set_index('date').DTB3.apply(pd.to_numeric,errors='coerce').ffill()/100
D={}
def run(x,N=None,h=None,c=.0005):
    """position +1 = collect fixed, pay floating. N None = always"""
    if N is None: pos=pd.Series(1.,x.index)
    else:
        fl=x.f.shift(1).rolling(N,min_periods=N).mean()*365; e=(x.fix-fl); v=[];q=0
        for z in e:
            if q*z<=0 or z!=z: q=0
            if q==0 and abs(z)>h: q=np.sign(z)
            v.append(q)
        pos=pd.Series(v,x.index)
    roll=(x.c!=x.c.shift())&(pos!=0)&(pos.shift()==pos); turn=(pos-pos.shift().fillna(0)).abs(); t=tb.reindex(x.index,method='ffill')/365
    gross=pos*x.A; cost=c*(2*turn+2*roll); carry=.5*t*pos.abs(); return pd.DataFrame(dict(pos=pos,gross=gross,cost=cost,tb=carry,net=gross-cost-carry,net2=gross-2*cost-carry,rest=gross-.4*cost-carry))
def st(x,per='M'):
    q=x.groupby(x.index.to_period(per)).sum(); n=12 if per=='M' else 4; return 100*n*q.mean(),100*n*q.std()/len(q)**.5
