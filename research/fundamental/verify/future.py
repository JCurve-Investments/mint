"""R4 exploratory: frozen rules elsewhere, selection, drift over time."""
import sys, json, glob, itertools; sys.path.insert(0,'/home/user/mint/research/fundamental/verify')
from rebuild import *
from scipy import stats as st
K=dict(gross=True,rawcap=True,simple=True,adjust=False); R={}; T=tb().shift(1)
def one(p,kind,cost,vol_t,bill,mult=1.):
    """frozen rule on daily closes p (dates as given). kind btc: 30 calendar days, decided and filled at the close; gold: 50/200 filled one session later. Profit above T-bills."""
    p=p.dropna(); p=p[p>0]; r=p.pct_change(); r=r.where(~(r>=4),0.) # a jump above +400% in a day is a relaunched ticker or a contract change
    ppy=365 if kind=='btc' else 252; v=ewvol(r,20,ppy,False); cal=pd.date_range(p.index[0],p.index[-1]); c=p.reindex(cal).ffill()
    on=(c>c.shift(30)) if kind=='btc' else (c.rolling(50).mean()>c.rolling(200).mean())&c.rolling(200).mean().notna(); on=on.reindex(p.index); raw=pd.Series(np.where(on&v.notna(),np.minimum(1,vol_t/v),0.),p.index)
    if kind!='btc': raw=raw.shift(1).fillna(0)
    w,k=sizes(np.minimum(raw,.85).values,np.nan_to_num(r.values),np.full(len(p),cost*mult),lambda a,b:0,.2,True,gross=True,raw=raw.values); w=pd.Series(w,p.index); dd=p.index.to_series().diff().dt.days.fillna(1).clip(upper=5); x=r-bill*T.reindex(p.index).ffill()*dd/365
    f=w.shift(1)*x-pd.Series(k,p.index); f=f.iloc[250:]; x=x.iloc[250:]; h=w.shift(1).iloc[250:]; return f,x,h
def summ(f,x,h):
    a=365.25*len(f)/((f.index[-1]-f.index[0]).days+1); return dict(sharpe=float(f.mean()/f.std()*a**.5) if f.std()>0 else 0.,hold=float(x.mean()/x.std()*a**.5),gain=float(100*a*(f-h.mean()*x).mean()),years=len(f)/a,start=str(f.index[0])[:10])
def group(D,kind,cost,vt,bill,name,mult=1.):
    F={k:one(p,kind,cost,vt,bill,mult) for k,p in D.items() if len(p.dropna())>=600}; S=pd.DataFrame({k:summ(*v) for k,v in F.items()}).T; s=S.sharpe.astype(float); d=s-S.hold.astype(float); X=pd.DataFrame({k:v[0] for k,v in F.items()}); C=X.corr(min_periods=250); n=len(s); rho=float((np.nansum(C.values)-n)/(max(n*(n-1),1)))
    b=X.div(X.std()).mean(axis=1); A=365.25*len(b)/((b.index[-1]-b.index[0]).days+1); o=dict(markets=n,mean_sharpe=round(float(s.mean()),2),median=round(float(s.median()),2),sd=round(float(s.std()),2),positive=round(float((s>0).mean()),2),mean_hold_sharpe=round(float(S.hold.astype(float).mean()),2),better_than_hold=round(float((d>0).mean()),2),median_gain_pts=round(float(S.gain.astype(float).median()),2),avg_corr=round(rho,2),basket_sharpe=round(float(b.mean()/b.std()*A**.5),2),mean_years=round(float(S.years.astype(float).mean()),1),se_of_mean=round(float((1/S.years.astype(float).mean()*(1+(n-1)*max(rho,0))/n)**.5),2))
    R[name]=o; print(name,o); return S,X
if __name__=='__main__':
    M={k:rd('y_'+k).close for k in ('SIF','PLF','PAF','HGF')}; S,_=group(M,'gold',.0005,.12,0,'other metals, gold rule'); print(S.round(2)); R['metals each']=S.round(2).to_dict('index')
    S,_=group({'GC':rd('y_GCF').close},'gold',.0005,.12,0,'gold itself, all years'); 
    f,x,h=one(rd('y_GCF').close,'gold',.0005,.12,0); [print('gold',a,z,summ(f[a:z],x[a:z],h[a:z])) for a,z in (('2001','2003'),('2004','2014-09'),('2014-10','2025'))]; R['gold by part']={a:summ(f[a:z],x[a:z],h[a:z]) for a,z in (('2001','2003'),('2004','2014-09'),('2014-10','2025'))}
    N='CLF NGF HOF ZCF ZWF ZSF KCF SBF CTF LEF 6AF 6BF 6EF 6JF ZNF ZBF ESF NQF'.split(); F={}
    for n in N:
        a=pd.read_csv(f'/tmp/e8/raw/b1/{n}.csv',index_col=0,parse_dates=True); a=a[~a.index.duplicated()][:'2025-06-30']; F[n]=a.close if 'close' in a else a.c
    group(F,'gold',.0004,.12,0,'18 other futures, gold rule'); group(F,'btc',.0004,.12,0,'18 other futures, 30-day rule at 12% volatility')
    c=rd('cm').p; f,x,h=one(c,'btc',.0010,.40,1); 
    for a,z in (('2011-04','2015-07-19'),('2015-07-20','2019'),('2020','2022'),('2023','2025-06-30')): R['Bitcoin '+a]={k:(round(v,2) if isinstance(v,float) else v) for k,v in summ(f[a:z],x[a:z],h[a:z]).items()}|dict(vol_btc=round(float(x[a:z].std()*365**.5),2)); print('BTC CoinMetrics',a,R['Bitcoin '+a])
    C=pd.read_parquet('/tmp/e8/raw/income/coins.parquet'); C=C[C.date<'2025-07-01']; C=C.sort_values(['s','date']); bad=('UPUSDT','DOWNUSDT','BULLUSDT','BEARUSDT'); st_={'BTCUSDT','USDCUSDT','TUSDUSDT','BUSDUSDT','PAXUSDT','USDPUSDT','FDUSDUSDT','DAIUSDT','EURUSDT','GBPUSDT','AUDUSDT','PAXGUSDT','WBTCUSDT','WBETHUSDT','USTCUSDT','AEURUSDT','EURIUSDT','XUSDUSDT','SUSDUSDT','USTUSDT','BTCSTUSDT'}
    D={}
    for s,g in C.groupby('s'):
        if s in st_ or s.endswith(bad): continue
        q=g.set_index(pd.to_datetime(g.date)); 
        if len(q)>=600 and (q.qv.rolling(30).median().max()>5e6): D[s]=q.c.reindex(pd.date_range(q.index[0],q.index[-1])).ffill()
    end=pd.Series({s:p.index[-1] for s,p in D.items()}); dead={s:p for s,p in D.items() if end[s]<pd.Timestamp('2025-06-01')}
    group(D,'btc',.0015,.40,1,'coins, Bitcoin rule'); group(D,'btc',.0015,.40,1,'coins, doubled costs',2.); group(dead,'btc',.0015,.40,1,'of these, coins that later died')
    B={k:v for k,v in D.items()}; 
    # relation of the rule on coins without Bitcoin's own influence: by half
    for a,z in (('2018','2020'),('2021','2022'),('2023','2025')): group({s:p[a:z] for s,p in D.items()},'btc',.0015,.40,1,f'coins {a} to {z}')
    # drift: volatility, efficiency, funding, bills
    c0=btc6(); c0=c0[c0.index.hour==0]; r=c0.pct_change(); fd=rd('fund'); fu=pd.Series(fd.c2.values,fd.index); P=pd.read_parquet(O+'parts.parquet'); W={}
    for y in range(2016,2026):
        s=str(y); k=np.abs(np.log(c0/c0.shift(30)))/np.log(c0).diff().abs().rolling(30).sum(); W[y]=dict(btc_vol=round(100*float(r[s].std()*365**.5)),trend_strength_30d=round(float(k[s].mean()),3),rule_sharpe_btc_half=round(float(P.rb[s].mean()/P.rb[s].std()*365**.5),2),avg_exposure=round(float(P.wb[s].mean()),2),funding_pct=round(100*float(fu[s].mean()*1095),1) if y>=2020 else None,tbill=round(100*float(T[s].mean()),1)); print(y,W[y])
    R['drift']=W; fm=fu.resample('MS').mean()*109500; R['funding']=dict(all=round(float(fm.mean()),1),last24_median=round(float(fm[-24:].median()),1),last12_mean=round(float(fm[-12:].mean()),1),last6_mean=round(float(fm[-6:].mean()),1)); print(R['funding'])
    y=np.array([W[k]['btc_vol'] for k in W]); print('vol trend per year',np.polyfit(range(len(y)),np.log(y),1)[0])
    json.dump(R,open('/home/user/mint/research/fundamental/verify/r4_future.json','w'),indent=1,default=float)
