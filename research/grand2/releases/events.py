"""Release table without prices: official value, forecast published before it, standardised surprise (+ = hawkish: hotter prices, stronger economy)."""
import pandas as pd,numpy as np,json,re
P='/home/user/w/data/r2/releases/'; CUT=pd.Timestamp('2025-07-01',tz='UTC')
def num(x):
    if not isinstance(x,str): return np.nan
    y=re.sub(r'[^0-9.\-]','',x.split('|')[0]); 
    return float(y)*({'K':1,'M':1000}.get(x.strip()[-1],1)) if y not in('','-','.') else np.nan
def ff():
    c=pd.read_csv(P+'cal/ff_hf.csv',usecols=range(7)); c=c[c.Currency=='USD'].copy()
    c['day']=c.DateTime.str[:10]            # Tehran calendar date = US release date (untimed rows are Tehran midnight)
    c['hm']=pd.to_datetime(c.DateTime,utc=True).dt.tz_convert('America/New_York').dt.strftime('%H:%M')
    c['a']=c.Actual.map(num); c['f']=c.Forecast.map(num); return c
def inv():
    d=json.load(open(P+'cal/inv.json')); r=[]
    for s in d['series']:
        for o in s['occurrences']:
            if o['occurrenceTime']<'2025-07-01': r.append((s['label'],o['occurrenceTime'],o['actual'],o['forecast']))
    r=pd.DataFrame(r,columns=['ev','t','a','f']); r['t']=pd.to_datetime(r.t,utc=True,format='mixed'); r['day']=r.t.dt.tz_convert('America/New_York').dt.strftime('%Y-%m-%d'); return r
# name -> (FF title, Investing label, hawkish sign, New York time)
M={'core_cpi':('Core CPI m/m',None,1,'08:30'),'cpi':('CPI m/m',None,1,'08:30'),'cpi_yy':('CPI y/y','US CPI YoY',1,'08:30'),'core_yy':(None,'US Core CPI YoY',1,'08:30'),
 'nfp':('Non-Farm Employment Change','US Nonfarm Payrolls',1,'08:30'),'ur':('Unemployment Rate','US Unemployment Rate',-1,'08:30'),'ahe':('Average Hourly Earnings m/m','US Average Hourly Earnings MoM',1,'08:30'),
 'claims':('Unemployment Claims','US Initial Jobless Claims',-1,'08:30'),'retail':('Retail Sales m/m','US Retail Sales MoM',1,'08:30'),'core_retail':('Core Retail Sales m/m',None,1,'08:30'),
 'ppi':('PPI m/m',None,1,'08:30'),'core_ppi':('Core PPI m/m',None,1,'08:30'),'gdp':('Advance GDP q/q',None,1,'08:30'),'core_pce':('Core PCE Price Index m/m',None,1,'08:30'),
 'adp':('ADP Non-Farm Employment Change','US ADP Employment Change',1,'08:15'),'ism':('ISM Manufacturing PMI',None,1,'10:00'),'ism_s':('ISM Services PMI',None,1,'10:00'),'jolts':('JOLTS Job Openings','US JOLTS Job Openings',1,'10:00'),'conf':('CB Consumer Confidence',None,1,'10:00')}
def build():
    F,I=ff(),inv(); out=[]
    for k,(a,b,s,hm) in M.items():
        x=F[F.Event==a][['day','a','f']].assign(src='ff') if a else None
        if b:
            y=I[I.ev==b][['day','a','f']].assign(src='inv')
            if k=='jolts': y[['a','f']]*=1000   # the two archives use different units
            y=y[y.day>(x.day.max() if x is not None else '2006')] if x is not None else y
            x=y if x is None else pd.concat([x,y])
        x=x[(x.day<'2025-07-01')&(x.day>='2007')].dropna(subset=['a','f']).drop_duplicates('day').sort_values('day').reset_index(drop=True)
        r=s*(x.a-x.f)
        def rob(v):                                     # mean absolute surprise, each capped at 4 medians (amendment 1)
            m=np.median(v); return (np.minimum(v,4*m) if m>0 else v).mean()*1.2533
        sc=r.abs().rolling(36,min_periods=12).apply(rob,raw=True).shift(1)      # past-only scale
        x['raw']=r; x['s']=(r/sc.clip(lower=1e-3)).clip(-3,3); x['name']=k
        x['t']=pd.to_datetime(x.day+' '+hm).dt.tz_localize('America/New_York').dt.tz_convert('UTC'); out.append(x)
    return pd.concat(out,ignore_index=True)
FAM={'CPI':['core_cpi','cpi','cpi_yy','core_yy'],'NFP':['nfp','ur','ahe'],'claims':['claims'],'other':['retail','core_retail','ppi','core_ppi','gdp','core_pce','adp','ism','ism_s','jolts','conf']}
W={'core_cpi':.5,'cpi':.25,'cpi_yy':.125,'core_yy':.125,'nfp':.5,'ur':.2,'ahe':.3}
def moments(e=None):
    """one row per (family, release time): weighted surprise; weights fixed beforehand, renormalised over what is available"""
    e=build() if e is None else e; r=[]
    for f,L in FAM.items():
        x=e[e.name.isin(L)&e.s.notna()&(e.t>='2017-08-17')]
        for t,g in x.groupby('t'):
            w=np.array([W.get(n,1/len(g)) for n in g.name]); r.append((f,t,float((w*g.s).sum()/w.sum()),len(g)))
    return pd.DataFrame(r,columns=['fam','t','s','n']).sort_values('t').reset_index(drop=True)
if __name__=='__main__':
    e=build(); print(e[e.t>='2017-08-17'].groupby('name').agg(n=('s','size'),sd=('s','std'),mean=('s','mean'),zero=('raw',lambda v:(v==0).mean()),last=('day','max')).round(2).to_string())
    m=moments(e); print(m.groupby(['fam',m.t.dt.year]).size().unstack(0))
    # agreement of the two archives
    F,I=ff(),inv()
    for k,(a,b,s,hm) in M.items():
        if a and b:
            z=F[(F.Event==a)&(F.day>='2017-08')].merge(I[I.ev==b],on='day',suffixes=('','2')); print(k,'both',len(z),'actual equal',((z.a-z.a2).abs()<1e-6).mean().round(3),'forecast equal',((z.f-z.f2).abs()<1e-6).mean().round(3),'mean abs gap',(z.f-z.f2).abs().mean().round(3))
    for s,k in (('CPIAUCSL','cpi'),('CPILFESL','core_cpi'),('PAYEMS','nfp')):
        a=pd.read_csv(P+f'alf/{s}.csv',parse_dates=['obs','vint']).sort_values('obs'); g=a.groupby('vint').val.apply(lambda v:(v.iloc[-1]/v.iloc[-2]-1)*100 if s!='PAYEMS' else v.iloc[-1]-v.iloc[-2]); g.index=g.index.strftime('%Y-%m-%d')
        z=e[(e.name==k)&(e.day>='2017-08')].copy(); z['g']=z.day.map(g); bad=z[(z.a-z.g).abs()>(.0501 if s!='PAYEMS' else .6)]; print(k,len(z),'without vintage',z.g.isna().sum(),'official mismatch',len(bad)); print(bad[['day','a','f','g']].to_string())

