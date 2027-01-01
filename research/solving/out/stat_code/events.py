import pandas as pd,numpy as np,statsmodels.api as sm
from scipy.stats import norm
from prep import P
import analyse as A
L='/home/user/solve/raw/lib/'; OUT='/home/user/solve/out/'; rng=np.random.default_rng(2)
day=lambda s:pd.DatetimeIndex(pd.to_datetime(s,utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize().unique())
f=pd.read_parquet(L+'fed_fomc.parquet'); FO=day(f[f.series_id=='fed.fomc_statement'].release_time_utc)
def fp(n): d=pd.read_parquet(L+f'alfred_{n}.parquet'); return d
cp=fp('CPILFESL'); CPI=day(cp[cp.first_print].release_time_utc); pr=fp('PAYEMS'); NFP=day(pr[pr.first_print].release_time_utc)
D=P.diff(); ev={'FOMC':FO,'CPI':CPI,'Jobs':NFP}; out=[]
allE=FO.union(CPI).union(NFP)
for a,s in(('GOLD','2008-06-03'),('BTC','2020-01-02')):
    r=D[a].loc[s:].dropna(); v=(r-r.mean())**2; nor=v[~v.index.isin(allE)].mean()
    for n,E in list(ev.items())+[('any',allE)]:
        m=v.index.isin(E); vals=v.values
        bs=[]
        for _ in range(1000):
            i=rng.integers(0,len(v),len(v)); mm=m[i]; vv=vals[i]; bs.append(vv[mm].mean()/vv[~mm].mean())
        out.append((a,n,m.sum(),m.mean()*100,v[m].sum()/v.sum()*100,v[m].mean()/v[~m].mean(),*np.quantile(bs,[.05,.95]),100*(v[m].sum()-m.sum()*nor)/v.sum()))
    q=np.sort(v)[::-1]; print(a,'biggest 1% of days share of variance',q[:len(q)//100].sum()/q.sum())
T=pd.DataFrame(out,columns='asset event n share_days share_var var_ratio lo hi excess_share_of_variance'.split()); print(T.round(2)); T.to_csv(OUT+'event_days.csv',index=False)
# identification on event days
rows=[]
for a,s in(('GOLD','2008-06-03'),('BTC','2020-01-02')):
  for x in('real10','y2'):
    for n,m in(('FOMC',D.index.isin(FO)),('CPI',D.index.isin(CPI)),('Jobs',D.index.isin(NFP)),('no event',~D.index.isin(allE))):
        d=D.loc[m,[a,x]].loc[s:].dropna(); z=sm.OLS(d[a]*100,sm.add_constant(d[x]*10)).fit(cov_type='HC1'); rows.append((a,x,n,len(d),z.params.iloc[1],z.bse.iloc[1],z.rsquared))
E_=pd.DataFrame(rows,columns='asset driver days n pct_per_10bp se r2'.split()); print(E_.round(2).to_string()); E_.to_csv(OUT+'event_betas.csv',index=False)
# core CPI surprise against the Cleveland nowcast made the day before
c=pd.read_parquet(L+'cleveland.parquet'); c=c[c.series_id=='cleveland.core_cpi_mom']; cp['rt']=pd.to_datetime(cp.release_time_utc,utc=True); c['rt']=pd.to_datetime(c.release_time_utc,utc=True)
R=[]
for _,z in cp[cp.first_print].iterrows():
    prev=cp[(cp.event_time==z.event_time-pd.DateOffset(months=1))&(cp.rt<=z.rt)].sort_values('rt'); q=c[(c.event_time==z.event_time)&(c.rt<z.rt-pd.Timedelta('12h'))].sort_values('rt')
    if len(prev) and len(q): R.append((z.rt.tz_convert('America/New_York').tz_localize(None).normalize(),(z.value/prev.value.iloc[-1]-1)*100-q.value.iloc[-1]))
S=pd.Series(dict(R)); S=S[S.abs()<1]; print('CPI surprises',len(S),S.std())
for a in('real10','y2','dollar','GOLD','BTC'):
    k=1 if a in('real10','y2') else 100
    for lab,h0,h1 in(('same day',-1,0),('next 5 days',0,5)):
        y=(P[a].shift(-h1)-P[a].shift(-h0)).reindex(S.index)*k; d=pd.concat([y,S],axis=1).dropna(); 
        if a=='BTC': d=d.loc['2020':]
        z=sm.OLS(d.iloc[:,0],sm.add_constant(d.iloc[:,1]/.1)).fit(cov_type='HC1'); print(a,lab,'per +0.1pt core CPI surprise',round(z.params.iloc[1],3),'se',round(z.bse.iloc[1],3),'n',len(d),'R2',round(z.rsquared,3))
# outside-only drivers, robustness
def r2(a,dr,s,e='2025-06-30',skip=None):
    W=P.loc[s:e,[a]+dr].ffill(limit=2).resample('W-WED').last().diff().dropna()
    if skip: W=W[(W.index<skip[0])|(W.index>skip[1])]
    z=sm.OLS(W[a],sm.add_constant(W[dr])).fit(); return round(z.rsquared,3),round(z.rsquared_adj,3),len(W)
mac=['shares_nq','fear_vix','dollar','real10','infl10','y2','GOLD','netliq']
print('BTC macro only 2020-',r2('BTC',mac,'2020-01-02'),'ex Mar20',r2('BTC',mac,'2020-01-02',skip=('2020-02-20','2020-04-15')),'2018-19',r2('BTC',mac,'2018-01-02','2019-12-31'),'2020-22',r2('BTC',mac,'2020-01-02','2022-12-31'),'2023-25',r2('BTC',mac,'2023-01-01'))
print('BTC all ex Mar20',r2('BTC',A.S['BTC']['dr'],'2020-01-02',skip=('2020-02-20','2020-04-15')))
g=A.S['GOLD']['dr']
for s,e in(('2008-06-03','2014-12-31'),('2015-01-01','2021-12-31'),('2022-01-01','2025-06-30')): print('GOLD',s,r2('GOLD',g,s,e))
# the 2022- drift: gold not explained by yields
W=P.loc['2008-06-03':,['GOLD','dollar','real10']].resample('W-WED').last().diff().dropna(); z=sm.OLS(W.GOLD.loc[:'2021'],sm.add_constant(W[['dollar','real10']].loc[:'2021'])).fit()
w2=W.loc['2022':]; print('2022-Jun25 gold log move %',w2.GOLD.sum()*100,'from dollar+real yield %',(w2[['dollar','real10']]*z.params[1:]).sum().sum()*100)
print('co-movers weekly R2: ',{(a,x):round(P[[a,x]].resample('W-WED').last().diff().dropna().corr().iloc[0,1]**2,2) for a,x in(('GOLD','silver'),('GOLD','miners'),('BTC','eth'),('BTC','coin'),('BTC','mstr'))})
# level two
W=P.resample('W-WED').last().diff()
for y,xs in dict(real10=['y2'],dollar=['y2','real10','shares'],fear_vix=['shares'],infl10=['oil','shares']).items():
    d=W.loc['2008-06':,[y]+xs].dropna(); z=sm.OLS(d[y],sm.add_constant(d[xs])).fit(); print('level2',y,'~',xs,round(z.rsquared,2))
for y in('real10','y2','dollar'):
    v=D[y].loc['2008-06':].dropna()**2; m=v.index.isin(allE); print('event days',y,round(m.mean()*100,1),'% days',round(v[m].sum()/v.sum()*100,1),'% var')
f=P.funding.dropna(); b=P.BTC
for h in(5,20,60): d=pd.concat([f,b.diff(h),f.shift(h)],axis=1).dropna(); print('funding level vs past',h,'d BTC corr',round(d.iloc[:,0].corr(d.iloc[:,1]),2))
s=P.stable.diff(20); print('stable growth 20d vs past 20d BTC',round(s.corr(b.diff(20).shift(20)),2),'same',round(s.corr(b.diff(20)),2),'BTC next 20',round(s.corr(b.diff(20).shift(-21)),2))
# power
rw=[(r,m,((norm.ppf(.975)+norm.ppf(.8))/np.arctanh(r))**2+3) for r in(.02,.05,.10,.15) for m in(1,5,20)]
T=pd.DataFrame(rw,columns=['link','markets','bets']); T['years_weekly']=T.bets/52/T.markets
T['years_weekly_holm20']=((norm.ppf(1-.025/20)+norm.ppf(.8))/np.arctanh(T.link))**2/52/T.markets; T.to_csv(OUT+'power.csv',index=False); print(T.pivot(index='link',columns='markets',values='years_weekly').round(1)); print(T.pivot(index='link',columns='markets',values='years_weekly_holm20').round(1))
for a,n in(('GOLD',4600/5),('BTC',1375/5)): print(a,'smallest weekly link visible, one test / 62 tests',round(np.tanh((1.96+.84)/np.sqrt(n)),3),round(np.tanh((norm.ppf(1-.025/62)+.84)/np.sqrt(n)),3))
