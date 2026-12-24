"""Best MINT rebuilt from raw prices and the written rules only (PLAN.md R1). No MINT code is imported."""
import numpy as np, pandas as pd
O='/tmp/e8/raw/fund1_verify/'; A,Z='2020-01-01','2025-06-26'
def rd(n): return pd.read_parquet(O+n+'.parquet')
def btc6(src='mix'):
    """price at each 00/06/12/18 UTC = close of the hour ending there"""
    c=rd('cb').c; b=rd('bn')['c4']
    s={'mix':pd.concat([c[:'2017-08-17 03:00'],b]),'cb':c,'bn':b}[src]; s=s.copy(); s.index=s.index+pd.Timedelta('1h')
    g=pd.date_range(s.index[0].ceil('6h'),'2025-07-01 00:00',freq='6h'); return s.reindex(s.index.union(g)).ffill().reindex(g)[:'2025-06-30 18:00']
def ewvol(r,hl=20,ann=365.,adjust=True): return np.sqrt((r**2).ewm(halflife=hl,adjust=adjust).mean()*ann)
def sizes(target,ret,cost_u,idle,band=.2,brake=True,release='15%',drift=False,on=None,gross=False,raw=None,cap=.85,blag=0):
    """target[t] is decided and filled at t, earns ret[t+1]; returns held weight after t, cost at t"""
    """gross: the brake sees price profit only, no costs or income (what the engine does; not in the documents). raw: size before the cap, so that halving comes first (also undocumented)"""
    n=len(target); w=np.zeros(n); c=np.zeros(n); h=0.; e=1.; pk=1.; br=False; pb=False
    for t in range(n):
        if t:
            g=h*ret[t]+(0 if gross else idle(h,t)); e*=1+g
            if drift: h=h*(1+ret[t])/(1+g)
        pk=max(pk,e); dd=e/pk-1
        br=(dd<=-.15) if release=='15%' else (dd<=-.15 or (br and dd<0))
        ub=pb if blag else br; pb=br
        x=target[t]*(.5 if ub and brake else 1.) if raw is None else min(cap,raw[t]*(.5 if ub and brake else 1.))
        if (x==0 and h!=0) or abs(x-h)>band: c[t]=abs(x-h)*cost_u[t]; e*=1-(0 if gross else c[t]); h=x
        w[t]=h
    return w,c
def btc(src='mix',simple=False,adjust=True,cap=.85,tv=.40,look=30,hl=20,band=.2,start='2015-07-20',hours=(0,6,12,18),fund=.03,up=.01,pair=.75,tbill=None,mult=1.,release='15%',drift=False,brake=True,px=None,gross=False,rawcap=False,costday=0,units=False):
    p=btc6(src) if px is None else px; p=p[start:]; W=[];C=[]
    for h in hours:
        q=p[p.index.hour==h]; r=q.pct_change(); v=ewvol(r if simple else np.log(q).diff(),hl,365,adjust); on=(q>q.shift(look))
        t=np.where(on&v.notna(),np.minimum(cap,tv/v),0.); t=np.nan_to_num(t); raw=np.nan_to_num(np.where(on&v.notna(),np.minimum(1,tv/v),0.)) if rawcap else None; cu=np.nan_to_num((.0008+.02*v/np.sqrt(365)).values)*mult
        w,c=sizes(t,np.nan_to_num(r.values),cu,lambda x,i:-(x-pair)*fund/365-up/365,band,brake,release,drift,gross=gross,raw=raw,cap=cap)
        W.append(pd.Series(w,q.index)); C.append(pd.Series(c,q.index))
    r6=p.pct_change().fillna(0); k=len(hours); hold=lambda x:x.reindex(p.index).ffill().shift(1).fillna(0)
    w6=sum(x.reindex(p.index).ffill().fillna(0) for x in W)/k; c6=sum(x.reindex(p.index).fillna(0) for x in C)/k
    g=w6.shift(1).fillna(0)*r6 if not units else sum((hold(x)*p.diff()/p[x.index].reindex(p.index).ffill().shift(1)).fillna(0) for x in W)/k; f=-(w6.shift(1).fillna(0)-pair)*fund/365/4-up/365/4
    # interval ending at time x belongs to the UTC day holding x-6h; a cost at x belongs to the day of x
    day=(p.index-pd.Timedelta('6h')).normalize(); D=pd.DataFrame({'price':g.groupby(day).sum(),'fund':f.groupby(day).sum()}); D['cost']=-c6.groupby((p.index-pd.Timedelta(seconds=costday)).normalize()).sum(); D['w']=w6.groupby(p.index.normalize()).mean(); D=D.fillna(0)
    D['r']=D.price+D.fund+D.cost; return D,w6
def tb(): 
    d=pd.read_csv(O+'dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; d=pd.to_numeric(d,errors='coerce').dropna()/100; return d[:'2025-06-30'].reindex(pd.date_range('1960-01-01','2025-06-30')).ffill()
def gold(px=None,cap=.85,tv=.12,fast=50,slow=200,hl=20,band=.2,avg='cal',vol='sess',fill=1,dated=0,start='2000-08-30',mult=1.,adjust=True,simple=False,fee=.0025,slip=.0007,idle=True,release='15%',brake=True,drift=False,gross=False,rawcap=False,blag=0):
    q=(rd('y_GCF').close if px is None else px).dropna()[start:]; cal=pd.date_range(q.index[0],q.index[-1]); k=q.reindex(cal).ffill()
    b=k if avg=='cal' else q; on=(b.rolling(fast).mean()>b.rolling(slow).mean())&b.rolling(slow).mean().notna()
    v=ewvol((k if vol=='cal' else q).pipe(lambda z:z.pct_change() if simple else np.log(z).diff()),hl,365 if vol=='cal' else 252,adjust)
    on=on.reindex(cal).ffill().astype(bool); v=v.reindex(cal).ffill(); t=pd.Series(np.where(on&v.notna(),np.minimum(1. if rawcap else cap,tv/v),0.),cal)
    # decision at 06 UTC of a session day uses calendar data to the day before; fill at that day's close (fill=1)
    T=(t.shift(1).reindex(q.index) if fill==1 else t.reindex(q.index) if fill==0 else t.shift(1).reindex(q.index).shift(1)).fillna(0).values
    r=q.pct_change().fillna(0); days=q.index.to_series().diff().dt.days.fillna(0).values; T3=tb().shift(1).reindex(q.index).values
    cu=np.nan_to_num((fee+slip+.02*v.reindex(q.index)/np.sqrt(365 if vol=='cal' else 252)).shift(0).values)*mult
    inc=lambda h,i:(1-h)*(T3[i]-.0025)*days[i]/365*idle
    w,c=sizes(np.nan_to_num(T),r.values,cu,inc,band,brake,release,drift,gross=gross,raw=np.nan_to_num(T) if rawcap else None,cap=cap,blag=blag); w=pd.Series(w,q.index); c=pd.Series(c,q.index)
    g=(w.shift(1).fillna(0)*r); wc=w.reindex(cal).ffill(); rf=tb().shift(1).reindex(cal)
    D=pd.DataFrame({'price':g.reindex(cal).fillna(0).shift(dated).fillna(0),'bill':((1-wc.shift(1).fillna(0))*(rf-.0025)/365)*idle,'cost':-c.reindex(cal).fillna(0).shift(-1 if dated==9 else 0).fillna(0),'w':wc}); D['r']=D.price+D.bill+D.cost; return D
def acct(b,g): i=b.index.intersection(g.index); return .5*b.r[i]+.5*g.r[i]
def stats(r,a=A,z=Z):
    r=r[a:z]; n=len(r); e=(1+r).cumprod(); x=r-tb().shift(1).reindex(r.index)/365; dd=e/np.maximum(e.cummax(),1)-1
    return dict(cagr=round(float(100*(e.iloc[-1]**(365/n)-1)),2),sharpe=round(float(r.mean()/r.std()*365**.5),3),sharpe_ex=round(float(x.mean()/x.std()*365**.5),3),vol=round(float(100*r.std()*365**.5),2),fall=round(float(100*dd.min()),2),days=n)
if __name__=='__main__':
    import json; R={}
    b,w6=btc(); g=gold(); base=acct(b,g); R['main']=stats(base); R['main_btc_half']=stats(b.r); R['main_gold_half']=stats(g.r); R['main_2016']=stats(base,'2016-01-01','2025-06-30')
    print({k:v for k,v in R.items()}); print('BTC changes/yr',(w6[A:Z].diff().abs()>1e-9).sum()/5.5/4,'gold trades',((g.w[A:Z].diff().abs()>1e-9)).sum())
    pd.DataFrame({'r':base,'rb':b.r,'rg':g.r,'wb':b.w,'wg':g.w}).dropna().loc[:'2025-06-30'].to_parquet(O+'rebuild.parquet')
    V={'btc simple returns':dict(b=dict(simple=True)),'btc vol seeded with first value':dict(b=dict(adjust=False)),'gold vol calendar days x365':dict(g=dict(vol='cal')),'gold averages over sessions':dict(g=dict(avg='sess')),'gold simple returns':dict(g=dict(simple=True)),
     'brake released only at new high':dict(b=dict(release='high'),g=dict(release='high')),'no brake':dict(b=dict(brake=False),g=dict(brake=False)),'weights drift between trades (no free reset)':dict(b=dict(drift=True),g=dict(drift=True)),'gold profit dated a day late':dict(g=dict(dated=1)),
     'gold filled at signal close':dict(g=dict(fill=0)),'gold filled one session later':dict(g=dict(fill=2)),'cap not on gold':dict(g=dict(cap=1.)),'book records start 2018':dict(b=dict(start='2017-11-01'),g=dict(start='2017-01-01')),'book records start 2019-10':dict(b=dict(start='2019-10-01'),g=dict(start='2019-01-01')),
     'btc Coinbase throughout':dict(b=dict(src='cb')),'gold source GLD':dict(g=dict(px=rd('y_GLD').adj,start='2004-11-18')),'gold source GLD, fund fee removed from price':dict(g=dict(px=rd('y_GLD').adj*np.exp(.004*(rd('y_GLD').index-pd.Timestamp('2004-11-18')).days/365),start='2004-11-18')),'costs x2':dict(b=dict(mult=2),g=dict(mult=2))}
    for k,v in V.items():
        s=stats(acct(btc(**v.get('b',{}))[0] if 'b' in v else b,gold(**v.get('g',{})) if 'g' in v else g)); R[k]=s; print(f"{k:50s}",s['cagr'],s['sharpe'],s['fall'],'| change',round(s['cagr']-R['main']['cagr'],2))
    x=b.r+(1-b.w.shift(1).fillna(0)-0).clip(0)*0; json.dump(R,open('/home/user/mint/research/fundamental/verify/r1_rebuild.json','w'),indent=1)
