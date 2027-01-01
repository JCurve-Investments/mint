"""Own rebuild of M2b from hourly bars: BTC, ETH dated dollar contract against the perpetual."""
import numpy as np,pandas as pd
f=pd.read_parquet('/tmp/payers/um.parquet'); u=pd.read_parquet('/tmp/payers/umf.parquet'); tb=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100
f=f[f.v>0]; f['dt']=pd.to_datetime(f.t,unit='s'); O=f.pivot_table(index='dt',columns='s',values='o'); Vq=(f.assign(q=f.v*f.c)).pivot_table(index=f.dt.dt.normalize(),columns='s',values='q',aggfunc='sum')
u['dt']=pd.to_datetime((u.t+60)//3600*3600,unit='s')
def book(coin,a='2023-01-01',b='2025-06-29',hs=1,ht=2,delay=0,cost=.0005,h=.08,n=7,ex=None):
    P=coin+'USDT'; Q=sorted(c for c in O if c.startswith(P+'_')); E={c:pd.to_datetime('20'+c[-6:])+pd.Timedelta(hours=8) for c in Q}; fu=u[u.s==P].set_index('dt').f.sort_index(); D=pd.date_range(pd.Timestamp(a)-pd.Timedelta(days=0),b); cur=None; pos=0; held=None; out=[]; pend=[]
    for d in D:
        ts=d+pd.Timedelta(hours=hs); tt=d+pd.Timedelta(hours=ht); ok=lambda c,t:t in O.index and O.at[t,c]==O.at[t,c]
        if cur and (E[cur]-d).days<=7: cur=None
        if cur is None:
            q=[c for c in Q if (E[c]-d).days>=30 and ok(c,ts) and ok(c,tt)]; cur=min(q,key=E.get) if q else None
        if cur is None: out.append((d,0,0,0,0,0)); pos=0; continue
        fl=fu[(fu.index<=ts)&(fu.index>ts-pd.Timedelta(days=n))].mean()*3*365; fx=np.log(O.at[ts,cur]/O.at[ts,P])/((E[cur]-ts).total_seconds()/86400)*365 if ok(cur,ts) else np.nan; e=fx-fl
        if e!=e or pos*e<=0: pos=0
        if pos==0 and abs(e)>h: pos=int(np.sign(e))
        pend.append((pos,cur)); w,c=pend[-1-delay] if len(pend)>delay else (0,cur)
        o=(held or (0,None)); tc=2*cost*(abs(w-o[0]) if o[1]==c else abs(w)+abs(o[0])); held=(w,c); g=0
        t2=tt+pd.Timedelta(days=1)
        if w:
            z=lambda t:np.log(O[c].loc[:t].dropna().iloc[-1]/O[P].loc[:t].dropna().iloc[-1]); pr=-(z(t2)-z(tt)); fn=-fu[(fu.index>tt)&(fu.index<=t2)].sum(); g=w*(pr+fn)
            out.append((d,w,g,tc,.5*abs(w)*tb.asof(d)/365,w*pr))
        else: out.append((d,0,0,tc,0,0))
    return pd.DataFrame(out,columns='d w g c tb pr'.split()).set_index('d')
def q(x): z=x.groupby(x.index.to_period('M')).sum(); y=x.groupby(x.index.to_period('Q')).sum(); return '%+.2f (%.2f by month, %.2f by quarter)'%(1200*z.mean(),1200*z.std()/len(z)**.5,400*y.std()/len(y)**.5)
for nm,k in dict(frozen={},delay={'delay':1},other_hour=dict(hs=13,ht=14),hour7=dict(hs=7,ht=9),fund30=dict(n=30),h4=dict(h=.04),h12=dict(h=.12),h6=dict(h=.06)).items():
    B={c:book(c,**k) for c in('BTC','ETH')}; M=pd.concat(B.values(),axis=1,keys=B); m=M.xs('g',axis=1,level=1)-M.xs('c',axis=1,level=1)-M.xs('tb',axis=1,level=1); d=m-M.xs('c',axis=1,level=1); g=m.mean(axis=1)
    print(nm,q(g),'double',q(d.mean(axis=1))[:5],'each',{c:q(m[c])[:12] for c in B},'time in',round(float((M.xs('w',axis=1,level=1)!=0).mean().mean()),2),'yr',(100*g.groupby(g.index.year).sum()).round(1).to_dict(),'price part %.2f funding %.2f'%(1e2*365*M.xs('pr',axis=1,level=1).mean(axis=1).mean(),1e2*365*(M.xs('g',axis=1,level=1)-M.xs('pr',axis=1,level=1)).mean(axis=1).mean()))
    if nm=='frozen':
        a=pd.read_csv('../payers/m2b_daily.csv',index_col=0,parse_dates=True).ret['2023':]; print(' link with his days',g.corr(a.reindex(g.index).fillna(0)),q(a)); z=g.groupby(g.index.to_period('M')).sum()*100; print(' best months',z.nlargest(3).round(2).to_dict(),'without them a year',(z.sum()-z.nlargest(3).sum())/2.5); print(' median $ traded a day in dated contracts since 2023, m',(Vq['2023':][[c for c in Vq if '_' in c]].sum(axis=1).median()/1e6).round(1))
