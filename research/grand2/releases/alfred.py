"""First-release values from ALFRED: the vintage of the release day itself. Release days from the Investing.com archive (clean UTC times).
The first version took days from the Forex Factory file, whose untimed rows are stamped midnight in Tehran = previous New York day: wrong, refetched."""
import pandas as pd,subprocess,io,sys,time,os,json
O='/home/user/w/data/r2/releases/alf/'; os.makedirs(O,exist_ok=True)
D={s['label']:s for s in json.load(open('/home/user/w/data/r2/releases/cal/inv.json'))['series']}
def days(l,a='2016-06'): return sorted({pd.Timestamp(o['occurrenceTime']).tz_convert('America/New_York').strftime('%Y-%m-%d') for o in D[l]['occurrences'] if a<=o['occurrenceTime']<'2025-07-01'})
S={'CPIAUCSL':'US CPI YoY','CPILFESL':'US CPI YoY','PAYEMS':'US Nonfarm Payrolls','ICSA':'US Initial Jobless Claims'}
for s,l in S.items():
    f=O+s+'.csv'
    if os.path.exists(f): continue
    dd=days(l); rows=[]
    for i in range(0,len(dd),10):
        d=dd[i:i+10]; st=(pd.Timestamp(d[0])-pd.Timedelta(days=120)).strftime('%Y-%m-%d')
        u=f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={','.join([s]*len(d))}&vintage_date={','.join(d)}&cosd={','.join([st]*len(d))}&coed={','.join(['2025-06-30']*len(d))}"
        t=''
        for k in range(4):
            t=subprocess.run(['curl','-s','-m','40',u],capture_output=True,text=True).stdout
            if t.startswith('observation'): break
            time.sleep(3)
        if not t.startswith('observation'): print('fail',s,d[0],t[:100],flush=True); continue
        x=pd.read_csv(io.StringIO(t),na_values='.')
        for col in x.columns[1:]:
            v=col.rsplit('_',1)[1]; z=x[['observation_date',col]].dropna(); z.columns=['obs','val']; rows.append(z.tail(3).assign(vint=pd.Timestamp(v)))
        time.sleep(.5)
    r=pd.concat(rows); r.to_csv(f,index=False); print(s,len(dd),r.vint.nunique(),flush=True)
