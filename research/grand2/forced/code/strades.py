"""Rule S with real trades: both legs as market orders of $5,000 at 1, 5, 20 and 60 seconds after the signal minute has ended (contract buy + coin sell, later the reverse). Fees .30% for the round trip; spread and slippage are in the prices."""
import io,zipfile,urllib.request;from burst import *;import pyarrow.csv as pc,pyarrow as pa
from concurrent.futures import ThreadPoolExecutor
pa.set_cpu_count(1)
def tr(kind,s,d):
    try:
        u=urllib.request.urlopen(f'https://data.binance.vision/data/{kind}/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip',timeout=60)
        if int(u.headers['content-length'])>120e6: return None
        z=zipfile.ZipFile(io.BytesIO(u.read()));raw=z.read(z.namelist()[0])
    except Exception: return None
    raw=raw if raw[:1].isdigit() else raw[raw.index(b'\n')+1:]
    t=pc.read_csv(pa.BufferReader(raw),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f1','f2','f5','f6'],true_values=['true','True'],false_values=['false','False']))
    ms=t['f5'].to_numpy();ms=ms//1000 if ms[0]>10**14 else ms;return t['f1'].to_numpy(),t['f2'].to_numpy(),ms,t['f6'].to_numpy(zero_copy_only=False).astype(bool)
def px(T,t0,sell,usd=5000):
    p,q,ms,bm=T;i=np.searchsorted(ms,t0);j=np.searchsorted(ms,t0+120000);k=np.flatnonzero(bm[i:j]==sell)+i
    if not len(k): return np.nan
    v=np.cumsum(p[k]*q[k]);n=np.searchsorted(v,usd)+1;return np.average(p[k][:n],weights=q[k][:n])
def day(a):
    (c,d),ev=a;s=c+'USDT';F=tr('futures/um',s,d);S=tr('spot',s,d)
    if F is None or S is None: return []
    R=[]
    for r in ev.itertuples():
        t=r.ts+60000;u=t+r.mins*60000;o=dict(c=c,d=d,ts=r.ts,mins=r.mins,minute_net=r.net)
        for lag in(1,5,20,60):
            a1=px(F,t+lag*1000,False)/px(S,t+lag*1000,True)-1;b1=px(F,u+lag*1000,True)/px(S,u+lag*1000,False)-1;o[f's{lag}']=1e4*(b1-a1)-30+r.fund
        R.append(o)
    return R
if __name__=='__main__':
    O={}
    for a,b in(('2023-01','2023-12'),('2024-01','2025-06')):
        _,e=main(a,b,[(.01,1,34)]);e['day']=pd.to_datetime(e.ts,unit='ms').dt.strftime('%Y-%m-%d');e=e[pd.to_datetime(e.ts+(e.mins+5)*60000,unit='ms').dt.strftime('%Y-%m-%d')==e.day]
        with ThreadPoolExecutor(2) as ex: x=pd.DataFrame([i for l in ex.map(day,list(e.groupby(['c','day']))) for i in l]).dropna()
        x.to_csv(RUN+f'strades_{a}.csv',index=False);z=x.groupby('d')[['minute_net','s1','s5','s20','s60']].mean();print(a,b,'events',len(x),'of',len(e),'days',len(z));print(pd.DataFrame(dict(by_day=z.mean(),se=z.std()/len(z)**.5,by_event=x[z.columns].mean(),share_pos=(x[z.columns]>0).mean())).round(2).T.to_string())
        O[a+'_'+b]=dict(events=len(x),of=len(e),days=len(z),by_day=z.mean().to_dict(),se=(z.std()/len(z)**.5).to_dict(),by_event=x[z.columns].mean().to_dict())
    json.dump(O,open(OUT+'S_trades_check.json','w'),indent=1,default=float)
