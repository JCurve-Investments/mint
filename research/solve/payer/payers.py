"""T1-T3: do the payers exist?"""
import sys,json,numpy as np,pandas as pd; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/barrier/third')
from data import table; Y='/tmp/payer_dl/y/'; Z='2025-06-30'
T=table(); g=T.gap; tb=T.tb
def yah(t):
    r=json.load(open(Y+t+'.json'))['chart']['result'][0]; i=pd.to_datetime(r['timestamp'],unit='s').normalize(); a=r['indicators']; v=a['adjclose'][0]['adjclose'] if 'adjclose' in a else a['quote'][0]['close']; s=pd.Series(v,i,dtype=float).dropna()[:Z]; return s[~s.index.duplicated()]
def hyst(a):
    h=np.zeros(len(a)); c=0.
    for i,x in enumerate(a):
        x=0 if not np.isfinite(x) else x
        if abs(x-c)>.2*max(x,1e-9): c=x
        h[i]=c
    return h
def err(m,B=12,n=4000):
    r=np.random.default_rng(1); x=np.asarray(m); L=len(x); i=((r.integers(0,L,(n,L//B+1))[:,:,None]+np.arange(B)).reshape(n,-1)[:,:L])%L; y=x[i]; return (y.mean(1)/y.std(1)*12**.5).std()
SR=lambda m:m.mean()/m.std()*12**.5
ev=dict(katrina=('2005-08-24','2005-10-31'),lehman=('2008-09-12','2008-10-31'),crisis=('2007-10-10','2009-03-09'),tohoku=('2011-03-10','2011-03-31'),irma=('2017-08-24','2017-09-30'),covid=('2020-02-20','2020-03-23'),y2022=('2022-01-03','2022-10-12'),ian=('2022-09-23','2022-10-31'))
def fund(name,px,mk,start,cost=.001,short=.005):
    r=px.pct_change(); r=r.where(r.abs()<.6); m=mk.pct_change().reindex(r.index); b=tb.reindex(r.index).fillna(0); R=r.mean(axis=1)-b; M=m-b
    R5,M5=R.rolling(5).sum(),M.rolling(5).sum(); beta=(R5.rolling(250).cov(M5)/M5.rolling(250).var()).clip(0,2); h=R-beta.shift(1)*M; h=h.fillna(0)
    w=(.10/(h.ewm(halflife=20).std()*252**.5)).clip(upper=2); w=pd.Series(hyst(w.values),h.index); H=w.shift(1).fillna(0); gp=pd.Series(h.index,h.index).diff().dt.days.fillna(1)
    o=H*h-H*beta.shift(1).fillna(1)*short*gp/365-w.diff().abs().fillna(0)*cost*(1+beta.fillna(1)); o=o[start:]; x=o.resample('ME').sum(); s,e=SR(x),err(x)
    print(f'{name}: reward {s:.2f} ({e:.2f}) n {len(x)} months, points {x.mean()*1200:.1f}, swing {x.std()*12**.5*100:.1f}, mean beta {beta[start:].mean():.2f}, mean size {H[start:].mean():.2f}; link with market {x.corr(M.resample("ME").sum().reindex(x.index)):.2f}'); print('   5-year parts',{int(a):round(SR(q),2) for a,q in x.groupby(x.index.year//5*5)},'| events',{k:round(100*o[a:b].sum(),1) for k,(a,b) in ev.items()}); return o
if __name__=='__main__':
    # T1
    yr={2002:7.7,2003:7.1,2004:6.4,2005:1.5,2006:12.3,2007:15.7,2008:2.3,2009:13.9,2010:11.3,2011:3.3,2012:10.5,2013:11.4,2014:6.3,2015:4.5,2016:6.9,2017:.5,2018:2.5,2022:-2.15,2023:19.69}
    sr={2002:8.77,2003:7.11,2004:6.56,2005:1.62,2006:12.02,2007:15.43,2008:2.45,2009:13.39,2010:11.13,2011:3.73,2013:10.85,2014:5.92}
    for k,v in sr.items(): yr[k]=v                                            # Swiss Re's own table where seen
    p=np.prod([1+v/100 for v in yr.values()]); rest=1.067**(23-1/12 if False else 22)/p; g3=rest**(1/3)-1; print('19 years seen; implied average of 2019-21: %.1f%% a year'%(100*g3))
    for k in(2019,2020,2021): yr[k]=100*g3
    yr[2024]=17.29; B=(1+tb).groupby(tb.index.year).prod(); e=pd.Series({k:v-100*(B[k]-1) for k,v in sorted(yr.items())}); print(e.round(1).to_dict()); print('index less bills: mean %.2f, sd of years %.2f, reward %.2f (%.2f), without 2023-24 %.2f, 2002-12 %.2f, 2013-22 %.2f, years below bills %d of %d'%(e.mean(),e.std(),e.mean()/e.std(),len(e)**-.5,e.drop([2023,2024]).mean(),e.loc[:2012].mean(),e.loc[2013:2022].mean(),(e<0).sum(),len(e))); e.to_csv('index_years.csv')
    op={2009:5.96,2010:5.15,2011:1.54,2012:8.57,2013:11.18,2014:6.43,2015:4.93,2016:5.50,2017:-4.39,2018:3.68,2019:.19}; b={k:100*((1+tb[f'{k-1}-10':f'{k}-09']).prod()-1) for k in op}; o=pd.Series({k:v-b[k] for k,v in op.items()}); ix=pd.Series({k:.75*e[k]+.25*e[k-1] for k in op}); print('Oppenheimer event fund less bills, years to September',o.round(1).to_dict(),'mean %.2f; index about %.2f'%(o.mean(),ix.mean()))
    # T2
    fx=lambda s:pd.to_numeric(pd.read_csv('/tmp/payer_dl/y/'+s+'.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna(); eur=fx('DEXUSEU'); chf=1/fx('DEXSZUS'); mk=yah('EZU'); I=mk.index
    P=pd.DataFrame({k:yah(k).reindex(I,method='ffill',limit=5)*(chf if k=='SREN.SW' else eur).reindex(I,method='ffill') for k in('MUV2.DE','HNR1.DE','SREN.SW','SCR.PA')}); print('raw moves over 40%:',{k:P[k].pct_change()[lambda z:z.abs()>.4].round(2).to_dict() for k in P})
    a=fund('MAIN European four less EZU',P,mk,'2002-01-01'); spy=yah('SPY'); U=pd.DataFrame({k:yah(k) for k in('RNR','EG','ACGL')}).reindex(spy.index); c=fund('RNR EG ACGL less SPY (survivors)',U,spy,'1997-01-01'); c2=fund('  the same from 2002',U,spy,'2002-01-01'); fund('double cost European',P,mk,'2002-01-01',.002,.01); pd.DataFrame(dict(euro=a,us=c)).to_csv('reinsurers_daily.csv')
