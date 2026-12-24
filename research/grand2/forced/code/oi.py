"""Open interest around 5% fills (no gate), design 2020-09 to 2022-12 and 2023: does a fall in open contracts mark the forced sales that pay?"""
import io,zipfile,urllib.request,urllib.error,time;from final import *;from concurrent.futures import ThreadPoolExecutor
MD='/home/user/w/data/r2/forced/metrics/';os.makedirs(MD,exist_ok=True)
def dl(a):
    s,d=a;f=MD+f'{s}_{d}.csv'
    if os.path.exists(f): return
    for k in range(3):
        try: z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f'https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip',timeout=30).read()));open(f,'wb').write(z.read(z.namelist()[0]));return
        except urllib.error.HTTPError as e:
            if e.code==404: return
        except Exception: time.sleep(1)
for a,b in(('2020-09','2022-12'),('2023-01','2023-12')):
    g=get('A0.05|none','h4',a=a,b=b).copy();g['net']=100*taker(g);g['d']=pd.to_datetime(g.ts,unit='ms').dt.strftime('%Y-%m-%d')
    g=g.sample(min(len(g),2500),random_state=1)
    with ThreadPoolExecutor(16) as ex: list(ex.map(dl,set(zip(g.name,g.d))))
    R=[]
    for (s,d),q in g.groupby(['name','d']):
        f=MD+f'{s}_{d}.csv'
        if not os.path.exists(f): continue
        m=pd.read_csv(f);t=(pd.to_datetime(m.create_time)-pd.Timestamp('1970-01-01'))//pd.Timedelta('1ms');o=m.sum_open_interest.values.astype(float);t=t.values;k=np.argsort(t);t,o=t[k],o[k]
        for r in q.itertuples():
            f=lambda z:(lambda j:o[j] if j>=0 and z-t[j]<900000 else np.nan)(np.searchsorted(t,z,'right')-1)
            R.append((r.day if 'day' in q else r.ts//86400000,r.net,r.breadth,f(r.ts-300000)/f(r.ts-3900000)-1,f(r.ts+900000)/f(r.ts-300000)-1))
    x=pd.DataFrame(R,columns='day net breadth oi_before oi_during'.split()).dropna();print(a,b,'fills with open interest',len(x),'of',len(g))
    for f in('oi_before','oi_during'):
        for lab,z in(('all',x),('gate on',x[x.breadth>=.25]),('gate off',x[x.breadth<.25])):
            b_=pd.qcut(z[f],4);print(f'{f:10s}{lab:9s}','  '.join(f'[{100*i.left:.0f}..{100*i.right:.0f}%] {h.groupby("day").net.mean().mean():.2f}({h.groupby("day").net.mean().std()/h.day.nunique()**.5:.2f})' for i,h in z.groupby(b_,observed=True)))
