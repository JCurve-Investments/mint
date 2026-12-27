"""Panel of incomes: daily return above cash after running costs, own calendar, plus opening cost and facts known beforehand. usage: build.py dev | conf
conf prints counts only, never results."""
import sys,json,glob,os,numpy as np,pandas as pd,pickle
W='/home/user/w/';D=W+'data/r3/learner/';OUT=W+'run/r3/learner/';END=pd.Timestamp('2025-07-01');INC=W+'data/p226c2/income/'
DEVT=['Value','Investment','Debt Issuance','Size','Accruals','Low Leverage'];CONFT=['Momentum','Quality','Profitability','Low Risk','Profit Growth','Seasonality','Short-Term Reversal']
TURN={'Short-Term Reversal':.9,'Seasonality':.9,'Momentum':.35,'Profit Growth':.3,'Low Risk':.25,'Quality':.1,'Profitability':.1,'Accruals':.07,'Value':.06,'Investment':.05,'Debt Issuance':.05,'Low Leverage':.05,'Size':.03}
YR=dict(cop_at=2016,op_at=2016,gp_atl1=2013,iskew_capm_21d=2016,iskew_hxz4_21d=2016,ivol_capm_21d=2006,ivol_hxz4_21d=2006,niq_at_chg1=2012,niq_be_chg1=2012,ope_bel1=2015,saleq_gr1=2012)  # by hand, missing in the source list
def tbill():
    x=pd.read_csv(W+'data/p226/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0];x=pd.to_numeric(x,errors='coerce').dropna()/100;return x[x.index<END].reindex(pd.date_range('1928-01-01','2025-06-30')).ffill().fillna(.015)
TB=tbill()
def trend(r,cost,LS=(63,126,252)):
    lp=np.log1p(r).cumsum();pos=sum(np.sign(lp-lp.shift(L)) for L in LS)/len(LS);p=pos.shift(2);return (p*r-cost*p.diff().abs().fillna(p.abs())).dropna()   # signal at close t, trade at close t+1
def jkp(themes):
    p=pd.read_parquet(D+'jkp/usa.parquet').astype(float);l=pd.read_csv(D+'jkp/lab.csv').set_index('characteristic').cluster
    m=pd.read_csv(D+'jkp/mkt.csv',index_col='date',parse_dates=True).ret.reindex(p.index);d=pd.read_excel(D+'jkp/det.xlsx');d=d[d.abr_jkp.notna()].drop_duplicates('abr_jkp').set_index('abr_jkp');yr=d.cite.astype(str).str.findall(r'(?:19|20)\d\d').str[0]
    L=[]
    for n in p.columns:
        th=l[n]
        if th not in themes: continue
        x=p[n].dropna();x=x[x.index>='1950-01-01'];mm=m[x.index].fillna(0);b=(x.rolling(750,min_periods=250).cov(mm)/mm.rolling(750,min_periods=250).var()).shift(2)
        r=(x-b*mm).dropna()-TURN[th]*4*12*.001/252-.005/252;y=yr.get(n);y=YR.get(n) or int(y)
        L.append(dict(name=n,fam=th,r=r,open=.002,A=252,known={'published':y}))
    return L
def load_y(f): r=json.load(open(f))['chart']['result'][0];s=pd.Series(r['indicators']['quote'][0]['close'],pd.to_datetime(np.array(r['timestamp'],dtype='int64'),unit='s').normalize(),dtype=float).dropna();s=s[(s>0)&(s.index<END)];return s[~s.index.duplicated()]
def yah(): y=pd.read_parquet(W+'data/p226/tech1/yahoo.parquet',columns=['date','c','m']);y['date']=pd.to_datetime(y.date);return y[y.date<END]
def cap(r): r=r.copy();r[r>1]=0;return r.clip(-.5,1)
def fx(): 
    o={}
    for f in sorted(glob.glob(INC+'fred_DEX*.csv')):
        n=os.path.basename(f)[5:-4];s=pd.to_numeric(pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna();s=s[s.index<END];o[n]=(s if n in('DEXUSAL','DEXUSEU','DEXUSNZ','DEXUSUK') else 1/s)['1973-03-01':].pct_change().dropna()
    return o
def dev():
    L=jkp(DEVT)
    for n,r in fx().items(): L.append(dict(name='trend '+n,fam='currency trend',r=trend(cap(r),.0004),open=.0004,A=252,known={}))
    y=yah();old={'^GSPC':load_y(D+'idx/GSPC.json')['1928-01-01':],'^N225':load_y(D+'idx/N225.json'),'^IXIC':load_y(D+'idx/IXIC.json')};S={m:g.set_index('date').c.dropna() for m,g in y[y.m.str.startswith('^')&~y.m.isin(['^IRX','^VIX','^TNX'])].groupby('m')};S.update(old);S['^BVSP']=S['^BVSP']['1995-01-01':]
    for m,s in S.items():
        r=cap(s.pct_change().dropna());g=r.index.to_series().diff().dt.days.clip(upper=5).fillna(1);r=r+(.03-TB.reindex(r.index).fillna(.015))*g/365;L.append(dict(name='trend '+m,fam='index trend',r=trend(r,.0003),open=.0003,A=252,known={}))
    z=np.load(W+'run/r2/experts.npz');d=pd.to_datetime(z['day'].astype('datetime64[D]'))
    FN=eval([l for l in open(W+'r/research/grand2/intraday/code/feats.py') if l.startswith('FN=')][0][3:])
    for i,n in enumerate(FN):
        for sg in (1,-1): L.append(dict(name=f'coin {n}{"+" if sg>0 else "-"}',fam='coin signals',r=pd.Series(sg*z['g'][:,i]-3e-4*z['t'][:,i],d)['2020-07-01':'2025-06-30'],open=.0003,A=365,known={}))
    return L
def conf():
    L=jkp(CONFT);y=yah();raw=[m for m in y.m.unique() if m.endswith('=F') and m[0]!='6' and m[:2] not in('ZB','ZF','ZN','ZT')]
    for m in raw: s=y[y.m==m].set_index('date').c.dropna();L.append(dict(name='trend '+m,fam='raw material and gold trend',r=trend(cap(s[s>0].pct_change().dropna()),.0004),open=.0004,A=252,known={}))
    cc=dict(DEXCAUS='CA',DEXDNUS='DK',DEXJPUS='JP',DEXKOUS='KR',DEXNOUS='NO',DEXSDUS='SE',DEXSFUS='ZA',DEXSZUS='CH',DEXUSAL='AU',DEXUSEU='EZ',DEXUSNZ='NZ',DEXUSUK='GB',DEXBZUS='BR',DEXINUS='IN',DEXMXUS='MX')
    def rate(c):
        s=None
        for k in('IR3TIB01','IRSTCI01'):
            f=f'{INC}fred_{k}{c}M156N.csv'
            if os.path.exists(f): x=pd.to_numeric(pd.read_csv(f,index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100;s=x if s is None else s.combine_first(x)
        return s
    us=rate('US')
    for n,r in fx().items():
        if n not in cc: continue
        i=rate(cc[n]);gap=(i-us).dropna();gap.index=gap.index+pd.DateOffset(months=1);g=gap.reindex(r.index,method='ffill',limit=60);p=np.sign(g).shift(2);dd=r.index.to_series().diff().dt.days.clip(upper=5).fillna(1)
        x=(p*(cap(r)+g.shift(2)*dd/365)-.0004*p.diff().abs().fillna(0)-.001/252).dropna();L.append(dict(name='carry '+n,fam='currency carry',r=x,open=.0004,A=252,known={'screen':(g.abs()-.001).reindex(x.index)}))
    f=pd.read_parquet(W+'data/p226c2/mind/funding.parquet');f['d']=pd.to_datetime(f.t,unit='s').dt.floor('D');f=f.groupby(['s','d']).f.sum().unstack(0);co=pd.read_parquet(INC+'coins.parquet');co['date']=pd.to_datetime(co.date);sp=co.pivot(index='date',columns='s',values='c');pp=pd.read_parquet(INC+'perp.parquet');pp['date']=pd.to_datetime(pp.date);pp=pp.pivot(index='date',columns='s',values='c')
    first=f.apply(lambda s:s.first_valid_index());N=[s for s in first.sort_values(kind='stable').index if s in sp and s in pp][:30]
    for s in N:
        a=pd.concat([f[s],sp[s].pct_change(),pp[s].pct_change()],axis=1).dropna();a=a[a.index<END];a.columns=['f','s','p'];x=.75*(a.f+(a.s-a.p).clip(-.1,.1))+.25*TB.reindex(a.index)/365-TB.reindex(a.index)/365
        L.append(dict(name='funding '+s,fam='coin funding',r=x,open=.0023,A=365,known={'screen':.75*365*a.f.rolling(7).mean()-.75*TB.reindex(a.index)}))
    mk=pd.read_csv(D+'jkp/mkt.csv',index_col='date',parse_dates=True).ret
    for q in sorted(glob.glob(D+'y/*.csv')):
        s=pd.read_csv(q,index_col=0,parse_dates=True).adj;r=(cap(s.pct_change().dropna())-TB.reindex(s.index)/252).dropna();mm=mk.reindex(r.index).fillna(0);b=(r.rolling(750,min_periods=250).cov(mm)/mm.rolling(750,min_periods=250).var()).shift(2);L.append(dict(name='relative trend '+os.path.basename(q)[:-4],fam='sector relative trend',r=trend((r-b*mm).dropna(),.001),open=.001,A=252,known={}))
    return L
def finish(L):
    """standardise, find the admission day"""
    for x in L:
        r=x['r'];r=r[r.index<END];floor=.05/np.sqrt(x['A']) if x['fam']=='coin funding' else 1e-5     # a funding pair's quiet days hide the failure of an exchange: swing never below 5% a year
        s=r.rolling(250,min_periods=250 if x['A']==252 else 90).std().shift(2).clip(lower=floor);z=(r/s).dropna();x['z']=z.values;x['day']=z.index;x['sd']=s[z.index].values;n=np.arange(1,len(z)+1);c=np.cumsum(z.values);v=np.cumsum(z.values**2);t=c/np.sqrt(np.maximum(v-c*c/n,1e-9))
        need=(5 if x['A']==252 else 2)*x['A'];me=np.r_[z.index.month[1:]!=z.index.month[:-1],True];ok=np.flatnonzero(me&(n>=need)&(t>=2));x['adm']=int(ok[0])+2 if len(ok) and ok[0]+2<len(z) else -1
        if 'screen' in x['known']: x['screen']=x['known']['screen'].reindex(z.index).ffill().fillna(0).values
        x['kz']=x['open']/x['sd']      # opening cost in daily swings
    return L
if __name__=='__main__':
    w=sys.argv[1];L=finish(dict(dev=dev,conf=conf)[w]());pickle.dump(L,open(OUT+w+'.pkl','wb'));t=pd.DataFrame([dict(fam=x['fam'],built=1,admitted=x['adm']>=0,first=x['day'][0].year) for x in L]).groupby('fam').agg(built=('built','sum'),admitted=('admitted','sum'),first=('first','min'));print(t.to_string(),'\nall',len(L),int((t.admitted).sum()));t.to_json(f'out/counts_{w}.json')
