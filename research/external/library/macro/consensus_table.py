"""Key consensus values from FF dump(s) and TE history -> /tmp/ext/macro/cons.parquet (date, key, ff, te, ...)"""
import pandas as pd,numpy as np,re,openpyxl,subprocess,io,sys,os
sys.path.insert(0,'/home/user/mw/research/external/library/macro');from consensus import num,git,cat
K={'CPI m/m':'cpi','Core CPI m/m':'core','CPI y/y':'cpiyoy','Non-Farm Employment Change':'nfp','Unemployment Rate':'ur','Unemployment Claims':'claims','Average Hourly Earnings m/m':'ahe','Retail Sales m/m':'retail','Core PCE Price Index m/m':'corepce','Advance GDP q/q':'gdp','ISM Manufacturing PMI':'ism','ISM Services PMI':'ismserv','PPI m/m':'ppi','Federal Funds Rate':'fed'}
h=pd.read_csv('/tmp/ext/macro/ff.csv',dtype=str);h=h[(h.Currency=='USD')&h.Event.isin(K)];h['date']=h.DateTime.str[:10];h['key']=h.Event.map(K)
for a,b in (('Forecast','ff'),('Actual','ffa'),('Previous','ffp')): h[b]=h[a].map(num)
h=h[['date','key','ff','ffa','ffp']].drop_duplicates(['date','key'])
T={'Inflation Rate MoM':'cpi','Core Inflation Rate MoM':'core','Inflation Rate YoY':'cpiyoy','Non Farm Payrolls':'nfp','Unemployment Rate':'ur','Initial Jobless Claims':'claims','Average Hourly Earnings MoM':'ahe','Retail Sales MoM':'retail','Core PCE Price Index MoM':'corepce','GDP Growth Rate QoQ Adv':'gdp','ISM Manufacturing PMI':'ism','ISM Services PMI':'ismserv','ISM Non-Manufacturing PMI':'ismserv','PPI MoM':'ppi','Fed Interest Rate Decision':'fed'}
MO=r'\s*(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|Q\d).*$'
w=openpyxl.load_workbook('/tmp/ext/macro/te/hist.xlsx',read_only=True);R=[]
pct={'cpi','core','cpiyoy','ur','ahe','retail','corepce','gdp','ppi','fed'}
def v(x,k):
    if isinstance(x,(int,float)): return x*100 if k in pct else x
    return num(str(x).replace('\xa0','')) if x is not None else np.nan
for s in w.worksheets[1:]:
    day=None
    for r in s.iter_rows(values_only=True):
        m=re.match(r'^\w+day (\w+ \d+ \d{4})',str(r[0]))
        if m: day=pd.to_datetime(m[1]).strftime('%Y-%m-%d');continue
        n=str(r[1] or '').replace('\xa0',' ');k=T.get(re.sub(MO,'',n).strip())
        if k and day: R.append((day,k,v(r[4],k),v(r[5],k),v(r[2],k)))
t=pd.DataFrame(R,columns=['date','key','te','tefc','tea']).drop_duplicates(['date','key'])
# EPSOFT scrape of March 2023
E=[];ls=git('dataset-forexfactory','ls-tree','-r','-z','HEAD').decode().split('\0')
fs=[(l.split('\t')[1],l.split()[2]) for l in ls if l.endswith('.csv')]
for (p,o),(_,b) in zip(fs,cat('dataset-forexfactory',[x[1] for x in fs])):
    q=re.findall(r'(\d{4}).(\d+)',p)
    if not q: print('skip',p);continue
    y,mo=q[0]
    x=pd.read_csv(io.BytesIO(b),dtype=str,on_bad_lines='skip')
    if 'Currency' not in x: continue
    x=x[(x.Currency=='USD')&x.Description.isin(K)]
    for r in x.itertuples():
        m=re.search(r'([A-Z][a-z]{2})\s?(\d+)$',str(r.Date).strip())
        if m: E.append((str(pd.to_datetime(f'{m[2]} {m[1]} {y}').date()),K[r.Description],num(r.Forecast)))
e=pd.DataFrame(E,columns=['date','key','ff23']).drop_duplicates(['date','key'])
c=h.merge(t,on=['date','key'],how='outer').merge(e,on=['date','key'],how='outer');c.to_parquet('/tmp/ext/macro/cons.parquet')
for k,g in c.groupby('key'):
    b=g.dropna(subset=['ff','te']);z=g.dropna(subset=['ff','ff23'])
    print(k,'ff',g.ff.notna().sum(),g[g.ff.notna()].date.min(),g[g.ff.notna()].date.max(),'| te',g.te.notna().sum(),'both',len(b),'same',round((abs(b.ff-b.te)<1e-6).mean(),3),'| ff23 both',len(z),'same',round((abs(z.ff-z.ff23)<1e-6).mean(),4))
