"""Own rebuild of five streams from raw files; timing test of the mix against the best system."""
from money_mix import *
O={}; RW='/tmp/e8/raw/'; X=pd.read_parquet(R+'streams.parquet'); END=pd.Timestamp('2025-07-01')
def ya(p):
    q=json.load(open(RW+p)); q=q['chart']['result'][0] if 'chart' in q else q; ix=pd.to_datetime(q['timestamp'],unit='s').normalize(); k=q['indicators']; s=pd.DataFrame(dict(a=k['adjclose'][0]['adjclose'],o=k['quote'][0]['open'],c=k['quote'][0]['close']),ix).dropna(); assert s.index.max()<END; return s[~s.index.duplicated()]
def cmpx(n,x): 
    y=X[n].dropna(); x=x.reindex(y.index).fillna(0); O[n]=dict(link=round(float(x.corr(y)),3),mine=sh(x),theirs=sh(y),pa=[round(36500*x.mean(),2),round(36500*y.mean(),2)])
tb=pd.read_csv(RW+'t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; tb=pd.to_numeric(tb,errors='coerce').dropna(); TB=(tb[tb.index<END]/36500).reindex(pd.date_range('2000-01-01','2025-06-30'),method='ffill')
c=pd.read_parquet(RW+'allcoins/coins.parquet'); c=c[~c.s.str.contains('USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI')]; C=c.pivot_table(index='date',columns='s',values='c').asfreq('D'); V=c.pivot_table(index='date',columns='s',values='qv').reindex(C.index)
def tc(dead=0.,lag=2,top=30,look=30,cost=.0015,drop=None):
    med=V.rolling(90,min_periods=90).median().where(C.notna().cumsum()>=200).shift(1); u=(med.rank(axis=1,ascending=False)<=top); u=u[u.index.day==1].reindex(C.index,method='ffill').fillna(False).astype(bool); w=((C>C.shift(look))&u)/top; h=w.shift(lag).fillna(0); r=C/C.shift(1)-1
    if dead: last=C.apply(lambda s:s.last_valid_index()); r=r.copy(); [r.__setitem__(k,r[k].where(r.index!=d+pd.Timedelta(days=1),dead)) for k,d in last.items() if d<pd.Timestamp('2025-06-29')]
    if drop: h=h.drop(columns=drop)
    return ((h*r.fillna(0)).sum(axis=1)-h.diff().abs().sum(axis=1)*cost-h.sum(axis=1)*TB.reindex(h.index).fillna(0))['2018-06-01':]
a=tc(); cmpx('trend_coins',a); O['trend_coins: delisting day -50%; without BTC, ETH; year Sharpes']=[sh(tc(dead=-.5)),sh(tc(drop=[q for q in C if q.split('USDT')[0].rstrip('.0') in ('BTC','ETH')])),{int(k):sh(v) for k,v in a.groupby(a.index.year)}]
O['trend_coins link with best weekly']=round(float(a.resample('W').sum().corr(best[a.index].resample('W').sum())),2)
# USDC-like leftovers in the 30 names
S,B=ya('v2/y_SPY.json').a,ya('v2/y_TLT.json').a; d=pd.concat([S,B],axis=1,keys=['s','b']).dropna(); r=d.pct_change().fillna(0); w=pd.Series(0.,d.index); pos=np.arange(len(d)); per=d.index.to_period('M')
for m in per.unique():
    i=pos[per==m]; 
    if len(i)<15 or i[0]==0: continue
    z=i[-1]-4; w.iloc[z+1:i[-1]+1]=np.sign(d.s.iloc[z]/d.s.iloc[i[0]-1]-d.b.iloc[z]/d.b.iloc[i[0]-1])
x=w*(r.b-r.s)-w.diff().abs().fillna(0)*.0006; cmpx('monthend_tlt',x.reindex(pd.date_range(x.index[0],'2025-06-30')).fillna(0))
p=json.load(open(R+'fomc.json')); s=ya('v2/y_SPY.json'); k=s.index.isin(pd.DatetimeIndex(p)); x=pd.Series(k*((s.o/s.c.shift(1)-1)-.0006),s.index).fillna(0); cmpx('fed_night',x.reindex(pd.date_range(x.index[0],'2025-06-30')).fillna(0))
f=pd.read_parquet(RW+'t3/funding.parquet'); f['d']=pd.to_datetime(f.t,unit='s').dt.normalize() if f.t.max()<1e11 else pd.to_datetime(f.t,unit='ms').dt.normalize(); O['funding stamp max']=str(f.d.max())
# timing
m=mix(X); b=best['2015':]; mm=m.reindex(b.index)
O['link of mix with best, mix moved by days -5..5']={i:round(float(b.corr(mm.shift(i))),3) for i in range(-5,6)}
for q in ('D','3D','W','2W','ME'):
    g=(lambda z:z) if q=='D' else (lambda z:z.resample(q).sum()); B_,M_=g(b),g(mm); N=len(B_)/10.5; n=.8*B_+.2*M_*1.4; v=100*N*(n.mean()*B_.std()/n.std()-B_.mean()); L=max(1,round(len(B_)/42)); xs=boot([B_.values,B_.values**2,n.values,n.values**2],lambda a_,aa,c_,cc:100*N*(c_*np.sqrt((aa-a_*a_)/(cc-c_*c_))-a_),L=L); O['gain measured by '+q]=[round(float(v),2),round(float(xs.std()),2),'link',round(float(B_.corr(M_)),2)]
print(json.dumps(O,indent=0,default=str))
