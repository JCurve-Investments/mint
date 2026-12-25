"""Question 4: slope and skew of option prices, and big losses while a trend is open. usage: q4.py"""
from lg import *
import urllib.request
O={};dn=lambda i:(pd.DatetimeIndex(i).normalize()-pd.Timestamp('1970-01-01')).days
def fr(f): x=pd.read_csv(f,index_col=0,parse_dates=True,na_values='.').iloc[:,0].dropna();return x[x.index<'2025-07-01']
j=json.load(open(RUN+'skewy.json'))['chart']['result'][0];sk=pd.Series(j['indicators']['quote'][0]['close'],pd.to_datetime(j['timestamp'],unit='s').normalize()).astype(float).dropna();sk=sk[~sk.index.duplicated()];assert sk.index.max()<pd.Timestamp('2025-07-01')
def rows(C,L,clues,H,tr,start):
    F=[];lc=np.log(C)
    for s in C:
        p=lc[s].dropna();r=p.diff().clip(-.6,.6);sd=r.rolling(20).std();f=pd.concat([p.shift(-k) for k in range(2,2+H)],axis=1).min(axis=1,skipna=False)-p.shift(-1)
        x=pd.DataFrame(dict(sdu=sd,on=p>p.shift(tr),v5=np.log(r.rolling(5).std()/sd),v60=np.log(sd/r.rolling(120,min_periods=60).std()),r5=(p-p.shift(5))/sd/5**.5,r20=(p-p.shift(tr))/sd/tr**.5,big=(f<-2*sd*H**.5).astype(float).where(f.notna()),nxt=np.expm1(p.shift(-2)-p.shift(-1)),s=s));F.append(x[x.on&(sd>.0005)])
    x=pd.concat(F);x=x.join(clues);x=x[x.index>=start].replace([np.inf,-np.inf],np.nan).dropna();x['d']=dn(x.index);return x.sort_values('d').reset_index(drop=True)
# shares
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','adj','kind']);bad=['ZB=F'];y=y[(y.kind=='other')&(y.date<'2025-07-01')&~y.m.str.contains('=')&(y.adj>0)];y['date']=y.date.astype('datetime64[ns]').dt.normalize();P=y.pivot(index='date',columns='m',values='adj')
vix=fr('/tmp/e8/raw/volopt/iv/VIXCLS.csv') if os.path.exists('/tmp/e8/raw/volopt/iv/VIXCLS.csv') else fr(RUN+'fr_VIXCLS.csv');v3=fr(RUN+'vxv.csv');lv=np.log(vix)
cl4=pd.DataFrame(dict(vix=lv,dvix=lv-lv.shift(5),slope=np.log(vix/v3),skew=np.log(sk.reindex(vix.index).ffill(limit=5)),dskew=np.log(sk.reindex(vix.index).ffill(limit=5)).diff(5)))
A=rows(P,None,cl4,5,21,'2007-12-04');B=['v5','v60','r5','r20','vix','dvix'];CC=['slope','skew','dskew'];first=dn(['2010-01-01'])[0]
O['shares'],a0,a1=compare(A,B,CC,'big',first,10);print('shares',A.s.nunique(),O['shares'])
for c in(['slope'],['skew','dskew']): O['shares only '+c[0]]=compare(A,B,c,'big',first,10)[0];print(c,{k:O['shares only '+c[0]][k] for k in('gain_pct','err_pct','t')})
O['shares: option prices at all over own past']=compare(A,B[:4],['vix','dvix']+CC,'big',first,10)[0];print('all options',O['shares: option prices at all over own past'])
O['shares money']=money(A,a0,a1,'nxt',.0005);print(O['shares money'])
# coins
D1={s:pd.read_parquet(D+f'k1h/{s}.parquet').set_index('t').c for s in UNI['depth']};X=pd.DataFrame(D1);X=X[X.index%24==23];X.index=pd.to_datetime(X.index//24*86400,unit='s');btc=pd.read_parquet(D+'k1h/BTCUSDT.parquet').set_index('t').c;btc=btc[btc.index%24==23];btc.index=pd.to_datetime(btc.index//24*86400,unit='s')
s=pd.read_csv('/tmp/e8/raw/volopt/skew_BTC.csv',index_col=0,parse_dates=True);iv=pd.read_csv('/tmp/e8/raw/btc_atm_iv_1d.csv',index_col=0,parse_dates=True).iloc[:,0];rb=np.log(btc).diff()
ck=pd.DataFrame(dict(bsd=np.log(rb.rolling(5).std()),bsd20=np.log(rb.rolling(20).std()),b5=np.log(btc).diff(5),lev=np.log(s.atm).reindex(btc.index).ffill(limit=3),rr=s.rr.reindex(btc.index).ffill(limit=3).rolling(3,min_periods=1).mean(),term=np.log(iv/s.atm).reindex(btc.index).ffill(limit=3)))
A2=rows(X,None,ck,5,21,'2022-01-01');B2=['v5','v60','r5','r20','bsd','bsd20','b5','lev'];f2=dn(['2022-10-01'])[0]
O['coins'],c0,c1=compare(A2,B2,['rr','term'],'big',f2,10);print('coins',O['coins']);O['coins money']=money(A2,c0,c1,'nxt',.001);print(O['coins money'])
for c in('rr','term'): O['coins only '+c]=compare(A2,B2,[c],'big',f2,10)[0]
t=(O['shares']['t']+O['coins']['t'])/2**.5;O['main']=dict(t=t,p=sf(t))
# ceiling and machine check: a planted warning of known strength; a clue moved in time
rs=np.random.default_rng(0)
for nm,A_,B_,f_ in(('shares',A,B,first),('coins',A2,B2,f2)):
    e=pd.Series(rs.normal(size=99999));sh=A_.groupby('d').big.mean();q=A_.copy();day=pd.Series(rs.normal(size=len(sh)),sh.index)+ .5*(sh-sh.mean())/sh.std();q['pl']=q.d.map(day);O['planted '+nm]=compare(q,B_,['pl'],'big',f_,10)[0]['t'];dd=sorted(A_.d.unique());k=300;mp=dict(zip(dd,np.roll(dd,k)));cc=CC if nm=='shares' else ['rr','term'];u=A_.drop_duplicates('d').set_index('d')[cc];q=A_.copy();q[cc]=u.reindex(q.d.map(mp)).values;O['moved '+nm]=compare(q,B_,cc,'big',f_,10)[0]['t']
print(O['main'],{k:v for k,v in O.items() if 'planted' in k or 'moved' in k});save('q4.json',O)
