"""Question 3: spread of the professional forecasters and the pay of trend following. usage: q3.py"""
from com import *
import urllib.request,time
def fred(i):
    f=RUN+f'fr_{i}.csv'
    if not os.path.exists(f):
        for k in range(4):
            try: b=urllib.request.urlopen(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={i}',timeout=60).read();break
            except urllib.error.HTTPError as e: b=b'';break
            except Exception: b=b'';time.sleep(2)
        open(f,'wb').write(b)
    if os.path.getsize(f)<50: return pd.Series(dtype=float)
    x=pd.read_csv(f,index_col=0,parse_dates=True,na_values='.').iloc[:,0].astype(float).dropna();x=x[x.index<'2025-07-01'];return x
ME=pd.period_range('1960-01','2025-06',freq='M');mo=lambda x:x.groupby(x.index.to_period('M')).mean().reindex(ME)
# the clue
def disp(n,v,pct=True):
    d=pd.read_excel(RUN+f'disp{n}.xlsx',sheet_name=v,header=None,na_values=['#N/A']);h=d.index[d[0].astype(str).str.startswith('Survey')][0];c=[k for k in d if str(d.loc[h,k]).replace(' ','').endswith('(T+3)') and '_D' in str(d.loc[h,k]) and 'P25' not in str(d.loc[h,k]) and 'P75' not in str(d.loc[h,k])];assert len(c)==1,(v,list(d.loc[h]))
    x=d.iloc[h+1:];return pd.Series(pd.to_numeric(x[c[0]],errors='coerce').values,[pd.Period(i,'Q') for i in x[0]])
DS=pd.DataFrame({'G':disp(2,'RGDP'),'P':disp(2,'PGDP'),'U':disp(1,'UNEMP')});DS=DS[DS.index<='2025Q2']
zz=(DS-DS.expanding(20).mean().shift(1))/DS.expanding(20).std().shift(1);Z=zz.clip(-3,3).mean(axis=1,skipna=False)
sp=pd.read_parquet(D+'lib/spf.parquet');st=sp.groupby(sp.vintage).available_time_utc.max();rel={}
for t in st: rel[pd.Period(t,'Q') if t.month%3!=1 or t.day>20 else pd.Period(t,'Q')]=t.tz_localize(None)
avail=pd.Series({q:rel.get(q,(q+1).start_time) for q in Z.index});M=pd.Series({p:Z[avail<p.start_time].iloc[-1] if (avail<p.start_time).any() else np.nan for p in ME})   # used from the first full month after release
def book(P,speeds,skip,V=36):
    """monthly equal-risk trend book; P log prices by month"""
    r=P.diff();sd=r.ewm(halflife=12,min_periods=12).std().shift(1);w=sum(np.sign(P-P.shift(k)) for k in speeds)/len(speeds);x=(w.shift(1+skip)*r/sd).clip(-6,6);n=x.notna().sum(axis=1);return x.mean(axis=1).where(n>=8)
def nw(y,X,L=6):
    X=np.c_[X,np.ones(len(X))];ok=np.isfinite(X).all(1)&np.isfinite(y);X,y=X[ok],y[ok];A=np.linalg.inv(X.T@X);b=A@X.T@y;u=X*(y-X@b)[:,None];S=u.T@u
    for k in range(1,L+1): g=u[k:].T@u[:-k];S+=(1-k/(L+1))*(g+g.T)
    return b,(A@S@A).diagonal()**.5,len(y)
if __name__=='__main__':
    O={}
    # modern panel, daily prices joined to months
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','adj','kind']);y=y[(y.kind!='share')&(y.kind!='bench')&(y.date<'2025-07-01')&(y.adj>0)&~y.m.isin(['^VIX','^IRX','DX-Y.NYB'])];y['date']=y.date.astype('datetime64[ns]')
    P=np.log(y.pivot(index='date',columns='m',values='adj')).ffill(limit=5);r=P.diff();bad=(r.abs()>.2)&(r.shift(-1).abs()>.2)&(np.sign(r)!=np.sign(r.shift(-1)));r=r.mask(bad|bad.shift(1,fill_value=False)).clip(-.3,.3);L=r.fillna(0).cumsum().where(P.notna());sd=r.ewm(halflife=40,min_periods=60).std().shift(1).clip(lower=.0004)
    w=sum(np.sign(L-L.shift(k)) for k in(21,63,252))/3;x=(w.shift(2)*r/sd).clip(-8,8);n=x.notna().sum(axis=1);b=x.mean(axis=1).where(n>=10);bm=b.groupby(b.index.to_period('M')).sum(min_count=10).reindex(ME);bm=bm[bm.index>='1990-01']
    vix=mo(fred('VIXCLS')).shift(1)
    # old panel
    C='US GB DE FR IT CA AU NL SE CH NO ES BE DK FI AT NZ IE ZA JP MX KR'.split();Q={}
    for c in C:
        s=fred(f'SPASTT01{c}M661N');
        if len(s): Q['s'+c]=np.log(mo(s))
        s=fred(f'IRLTLT01{c}M156N')
        if len(s): Q['b'+c]=-mo(s)*.07
    for c in 'EXUSUK EXCAUS EXJPUS EXGEUS EXFRUS EXITUS EXNEUS EXSZUS EXSDUS EXNOUS EXDNUS EXBEUS EXUSAL EXUSNZ EXSPUS EXAUUS'.split():
        s=fred(c)
        if len(s): Q['f'+c]=np.log(mo(s)).where(ME>=pd.Period('1973-01'))
    old=pd.DataFrame(Q);print('old markets',old.loc['1975-01'].notna().sum(),old.loc['1985-01'].notna().sum(),len(Q));ob=book(old,(12,),1);ob=ob[(ob.index<'1990-01')]
    def test(bk,ctl,nm):
        s=bk.std();bk=bk/s;X=pd.DataFrame({'z':M.reindex(bk.index),'c':ctl.reindex(bk.index)}).assign(y=bk).dropna();c=(X.c-X.c.mean())/X.c.std();be,se,n=nw(X.y.values,np.c_[X.z.values/X.z.std(),c.values]);hi=X.y[X.z>X.z.median()];lo=X.y[X.z<=X.z.median()];sh=lambda v:float(v.mean()/v.std()*12**.5)
        O[nm]=dict(slope_sharpe=be[0]*12**.5,err=se[0]*12**.5,t=be[0]/se[0],months=n,vix_slope=be[1]*12**.5,sharpe_high=sh(hi),sharpe_low=sh(lo),sharpe_all=sh(X.y));return be[0]*12**.5,se[0]*12**.5
    a=test(bm,vix,'1990_2025');vo=ob.rolling(12,min_periods=8).std().shift(1);c=test(ob,vo,'1969_1989');W=1/a[1]**2+1/c[1]**2;m=(a[0]/a[1]**2+c[0]/c[1]**2)/W;O['joined']=dict(slope_sharpe=m,err=W**-.5,t=m*W**.5,p=sf(m*W**.5))
    # neighbours: each forecast alone, no lag (clairvoyant by a quarter), by class, direction-free persistence
    MM=M.copy()
    for k in DS: M=pd.Series({p:zz[k][avail<p.start_time].iloc[-1] if (avail<p.start_time).any() else np.nan for p in ME});test(bm,vix,'1990 only '+k);test(ob,vo,'1969 only '+k)
    M=pd.Series({p:Z.get(p.asfreq('Q'),np.nan) for p in ME});test(bm,vix,'1990 spread of the running quarter known at once');test(ob,vo,'1969 known at once')
    M=pd.Series({p:Z.get((p+3).asfreq('Q'),np.nan) for p in ME});test(bm,vix,'1990 next quarter known now (ceiling)');test(ob,vo,'1969 next quarter known now (ceiling)');M=MM
    # money: 1.5 size above the past median of the clue, .5 below, against constant, at equal swing
    for nm,bk in(('1990',bm),('1969',ob)):
        z=M.reindex(bk.index);s=pd.Series(np.where(z>z.expanding(12).median().shift(1),1.5,.5),bk.index);q=pd.DataFrame(dict(a=bk*s,b=bk)).dropna();q=q/q.std()*.1/12**.5;d=(q.a-q.b);B=np.array([d.values[i:i+3].sum() for i in range(0,len(d)-2,3)]);O['money '+nm]=dict(points=float(d.mean()*1200),err=float(B.std()/len(B)**.5*400))
    # shuffled: move the clue in time by whole years
    rs=np.random.default_rng(0);t=[]
    X=pd.DataFrame({'z':M.reindex(bm.index),'c':vix.reindex(bm.index),'y':bm/bm.std()}).dropna()
    for k in range(24,len(X)-24,6): zr=np.roll(X.z.values,k);be,se,_=nw(X.y.values,np.c_[zr,X.c.values]);t.append(be[0]/se[0])
    O['moved_clues']=dict(sd_t=float(np.std(t)),share_above=float(np.mean(np.array(t)>O['1990_2025']['t'])));O['power']=dict(least_slope=float(W**-.5*(1.645+.84)));O['n_mkts']=int(n.max())
    save('q3.json',O)
    for k,v in O.items(): print(k,{a:round(b,3) for a,b in v.items()} if isinstance(v,dict) else v)
