"""Own version of C1, gold signal against always gold, and the count of independent bets. No team code."""
from core_a import *
from numba import njit
A='/tmp/e8/raw/fund1_arch/'; O={}
T=cut(pd.read_csv(A+'DTB3.csv',index_col=0,parse_dates=True)).iloc[:,0]; T=pd.to_numeric(T,errors='coerce').dropna().reindex(pd.date_range('1928-01-01','2025-06-30')).ffill().fillna(1.5)/100
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','c','m']); y=y[y.date<END]; C={}
def add(cls,m,s,cost,div=0.,bill=False,lo=1000):
    s=s.dropna(); s=s[s>0]; s=s[~s.index.duplicated()].sort_index(); r=s.pct_change(); r=r.where(r<2,0).dropna()+div
    if bill: r=r-T.shift(1).reindex(r.index)*r.index.to_series().diff().dt.days.clip(upper=5).fillna(1)/365
    if len(r)>lo: C.setdefault(cls,{})[m]=(r,s.reindex(r.index),cost)
old={}
for k in('GSPC','N225','IXIC'):
    r=json.load(open(A+f'y_{k}.json'))['chart']['result'][0]; s=pd.Series(r['indicators']['quote'][0]['close'],pd.to_datetime(r['timestamp'],unit='s').normalize()); old['^'+k]=s[(s.index<'1985')&(s.index>='1928')]
for m,x in y.groupby('m'):
    s=x.set_index('date').c
    if m[0]=='^' and m not in('^IRX','^VIX'):
        if m=='^BVSP': s=s['1995':]
        add('shares',m,pd.concat([old.pop(m),s]) if m in old else s,.0003,.03/252,True)
    elif m.endswith('=F') and m!='GC=F' and m[0]!='6' and m[:2] not in('ZB','ZF','ZN','ZT'): add('raw',m,s,.0004)
for m,s in old.items(): add('shares',m,s,.0003,.03/252,True)
fr=lambda s:pd.to_numeric(cut(pd.read_csv(A+s+'.csv',index_col=0,parse_dates=True)).iloc[:,0],errors='coerce').dropna()
for s in'DEXUSUK DEXJPUS DEXCAUS DEXSZUS DEXSDUS DEXNOUS DEXDNUS DEXUSAL DEXUSNZ DEXSFUS DEXSIUS DEXKOUS'.split(): x=fr(s)['1974':]; add('fx',s,x if s.startswith('DEXUS') else 1/x,.0004)
for s in'DCOILWTICO DCOILBRENTEU DGASNYH DHOILNYH DPROPANEMBTX'.split(): x=fr(s); add('raw',s,x[x>.01*x.median()],.0004)
for n in(1,2,3,5,7,10,20,30):
    v=fr(f'DGS{n}')/100; D=(1-(1+v/2)**(-2*n))/v; gap=v.index.to_series().diff().dt.days; r=(v.shift(1)*gap/365-D.shift(1)*v.diff())[gap<30].dropna(); add('bonds',f'DGS{n}',100*(1+r).cumprod(),.0004*min(1,D.mean()/8),0.,True)
c=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date','c','qv']); c=c[c.date<END]; bad={'BTC','USDC','BUSD','TUSD','PAX','USDP','FDUSD','DAI','UST','USTC','SUSD','AEUR','EURI','EUR','GBP','AUD','PAXG','WBTC','BTCST','XUSD','USD1','WBETH','BNSOL','USDS','USDSB'}
for m,x in c.groupby('s'):
    b=m[:-4]
    if b in bad or(b.endswith(('UP','DOWN','BULL','BEAR')) and b not in('JUP','SYRUP')) or x.qv.iloc[:90].median()<1e6: continue
    add('coins',m,x.set_index('date').c,.0015,lo=400)
@njit
def hold(t,r,c,band,lag):
    n=len(r); o=np.zeros(n); h=0.
    for i in range(n-1-lag):
        k=0.
        if abs(t[i]-h)>band or(t[i]==0 and h!=0) or t[i]*h<0: k=abs(t[i]-h)*c; h=t[i]
        o[i+1+lag]=h*r[i+1+lag]-k
    return o
def streams(cls,m,cap=2.,cm=1.):
    r,p,cost=C[cls][m]; coin=cls=='coins'; two=cls=='fx'; sd=pd.Series(evol(r.values),r.index); u=(sd.expanding(100).median()/sd).clip(upper=1.3).values
    P=np.exp(np.log1p(r).cumsum())
    if coin: x=np.log(P/P.shift(30))/(sd*30**.5)
    else:
        a,b=P.rolling(50).mean(),P.rolling(200).mean(); j=np.arange(1,201); kg=np.sqrt(((np.clip(1-j/200,0,None)-np.clip(1-j/50,0,None))**2).sum()); x=(a/b-1)/(sd*kg)
    x=x.values; s0=100 if coin else 200; f=lambda F:hold(np.nan_to_num(u*F),r.values,cost*cm,.25,0 if coin else 1)[s0:]
    on=np.sign(x) if two else(x>0)*1.; pr=np.clip(x,-cap if two else 0,cap); return r.index[s0:],f(on),f(pr),f(np.isfinite(x)*1.)
nz=lambda v:v/v.std() if v.std()>0 else v*0
R={}; keep={}
for cls in C:
    pp=365 if cls=='coins' else 252; D={}; W={}; S={}
    for m in C[cls]:
        ix,a,b,h=streams(cls,m); D[m]=pd.Series(nz(b)-nz(a),ix); W[m]=pd.Series(nz(a)-nz(h),ix); S[m]=pd.Series(a,ix)
    keep[cls]=S; d=pd.concat(D,axis=1,sort=True).mean(axis=1).dropna(); w=pd.concat(W,axis=1,sort=True).mean(axis=1).dropna(); q=[boot(z.values,min(pp,len(z)//5),3000,pp) for z in(d,w)]; R[cls]=dict(markets=len(D),C1=round(q[0][0]/100/pp**.5,3),se=round(q[0][1]/100/pp**.5,3),by_market_mean=round(float(np.mean([z.mean()*pp**.5 for z in D.values()])),3),share_better=round(float(np.mean([z.mean()>0 for z in D.values()])),2),signal_over_hold=round(q[1][0]/100/pp**.5,3),signal_se=round(q[1][1]/100/pp**.5,3)); print(cls,R[cls],flush=True)
v=np.array([R[k]['C1'] for k in R]); e=np.array([R[k]['se'] for k in R]); w=1/e**2; O['C1']=R|dict(pooled=[round(float((w*v).sum()/w.sum()),4),round(float(w.sum()**-.5),4)]); print(O['C1']['pooled'])
# independent bets, 2000-2025, without coins
X=pd.concat({m:s['2000':] for k in keep if k!='coins' for m,s in keep[k].items()},axis=1,sort=True); X=X[X.index.dayofweek<5]; wk=(X/X.std()).resample('W').sum(min_count=1); wk=wk.loc[:,wk.notna().sum()>150]
def bets(wk):
    c=wk.corr(min_periods=100); n=len(c); i=np.triu_indices(n,1); m=float(np.nanmean(c.values[i])); M=np.nan_to_num(c.values,nan=m); np.fill_diagonal(M,1); ev=np.linalg.eigvalsh(M).clip(0); s=float((wk.mean()/wk.std()).mean()*52**.5); b=wk.mean(axis=1); wmv=np.linalg.solve(.5*M+.5*np.eye(n),np.ones(n)); wmv/=wmv.sum(); return dict(markets=n,mean_link=round(m,3),bets_equal_weight=round(n/(1+(n-1)*m),1),bets_eigen=round(float(ev.sum()**2/(ev**2).sum()),1),bets_better_weights=round(float(1/(wmv@M@wmv)),1),mean_sharpe=round(s,3),basket=round(float(b.mean()/b.std()*52**.5),2))
O['bets']={'2000-2025':bets(wk),'2015-2025':bets(wk['2015':].loc[:,wk['2015':].notna().sum()>150])}; print(O['bets'])
# gold: signal against always holding
H,g,TB=prices(),gold(),bills(); WB=btc_weights(H); G={}
for a,z in(('2015-07-20','2025-06-26'),('2020-01-01','2025-06-26'),('2015-07-20','2019-12-31')):
    P={}
    for n,kw in(('signal',{}),('always',dict(always=True))): WG,dv=gold_weights(g,**kw); P[n]=account(H,g,TB,WB,WG,dv).r[a:z]
    x,yy=P['signal'],P['always']; k=x.std()/yy.std(); dd=boot((yy*k-x).values); G[a[:4]+'-'+z[:4]]=dict(always_minus_signal=round(dd[0],2),se=round(dd[1],2),signal=st(x,a,z),always=st(yy,a,z))
# longer: gold half alone from 2001
P={}
for n,kw in(('signal',{}),('always',dict(always=True))): WG,dv=gold_weights(g,start='2001-08-01',**kw); r=(WG.shift(1)*(g.pct_change()-TB.shift(1).reindex(g.index)*g.index.to_series().diff().dt.days/365)).dropna()-(WG.diff().abs()*.0032).reindex(g.index).fillna(0); P[n]=r.dropna()
x,yy=P['signal']['2001-10':],P['always']['2001-10':]; dd=boot((yy*x.std()/yy.std()-x).values,63,ppy=252); G['gold half alone 2001-2025']=dict(always_minus_signal_on_half=round(dd[0],2),se=round(dd[1],2),sharpe_signal=round(x.mean()/x.std()*252**.5,2),sharpe_always=round(yy.mean()/yy.std()*252**.5,2))
O['gold']=G; [print(k,v) for k,v in G.items()]
# cap
K={}
for a in('2015-07-20','2020-01-01'):
    WG,dv=gold_weights(g); x=account(H,g,TB,WB,WG,dv).r[a:'2025-06-26']
    for cp in(.7,1.): z=account(H,g,TB,btc_weights(H,cap=cp),WG,dv).r[a:'2025-06-26']; dd=boot((z*x.std()/z.std()-x).values); K[f'{a[:4]} Bitcoin cap {cp}']=[round(dd[0],2),round(dd[1],2)]
O['cap']=K
def cont(p,z,ann,lag):   # MINT with size in proportion to trend strength
    r=p.pct_change(); dv=pd.Series(evol(r.values),p.index); raw=np.minimum(1,(.4 if lag==0 else .12)/(dv*ann**.5))*z.reindex(p.index).clip(0,2); return raw.shift(lag),r
W2={}
for h in(0,6,12,18):
    q=H[H.index.hour==h]['2015-07-20':]; dv=pd.Series(evol(q.pct_change().values),q.index); raw,r=cont(q,np.log(q/q.shift(30))/(dv*30**.5),365,0); W2[h]=pd.Series(book(np.nan_to_num(raw.values),np.nan_to_num(r.values)),q.index)
cg=g.resample('D').last().ffill(); j=np.arange(1,201); kg=np.sqrt(((np.clip(1-j/200,0,None)-np.clip(1-j/50,0,None))**2).sum()); zg=((cg.rolling(50).mean()/cg.rolling(200).mean()-1).reindex(g.index)/(pd.Series(evol(g.pct_change().values),g.index)*kg)); raw,r=cont(g,zg,252,1); WG2=pd.Series(book(np.nan_to_num(raw['2014-09-29':].values),np.nan_to_num(r['2014-09-29':].values)),g['2014-09-29':].index); WG,dv=gold_weights(g)
x=account(H,g,TB,WB,WG,dv).r['2015-07-20':'2025-06-26']; z=account(H,g,TB,pd.DataFrame(W2),WG2,dv).r['2015-07-20':'2025-06-26']; dd=boot((z*x.std()/z.std()-x).values); O['proportional sizing on MINT']=[round(dd[0],2),round(dd[1],2),st(z)]; print(O['proportional sizing on MINT'])
print(K); put('arch',O)
