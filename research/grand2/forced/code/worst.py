"""Mark of the frozen book minute by minute (worst event, worst minute-level fall), largest exposure, volume of the entry minute (capacity). usage: worst.py design|2023|FINAL"""
import sys;from final import *
lab=sys.argv[1];k=pd.read_parquet(P+f'kept_{lab}.parquet');k['m']=pd.to_datetime(k.ts,unit='ms').dt.strftime('%Y-%m');EQ=0.;pk=0.;mdd=0.;W=[];V=[];ev=[]
for m,q in k.groupby('m',sort=True):
    d=load(m);ix={s:i for i,s in enumerate(d['S'])};T=d['Z'].shape[1];bo=ffill(d['Z'][ix['BTCUSDT'],:,0]);cur=np.zeros(T);ex=np.zeros(T)
    for r in q.itertuples():
        i=ix[r.name];t=min((r.ts-d['t0'])//60000+1,T-1);x=min((r.tx-d['t0'])//60000,T-1);o=d['Z'][i,:,0];c=ffill(d['Z'][i,t:x+1,3]);c=np.r_[c[:max(x-t,0)],r.px] if x>t else np.array([r.px])
        p=(c/o[t]-1)-(bo[t:t+len(c)]/bo[t]-1)-.0052/2;p[-1]=r.net;cur[t:t+len(c)]+=.005*p;cur[t+len(c):]+=.005*r.net;ex[t:t+len(c)]+=.005
        V.append(np.nansum(d['Z'][i,t,4]))
    pa=EQ+cur;run=np.maximum.accumulate(np.r_[pk,pa])[1:];mdd=max(mdd,(run-pa).max());pk=max(pk,run[-1])
    day=np.arange(T)//240;  # 4-hour blocks
    W.append((m,round(100*np.min(cur-np.maximum.accumulate(cur)),2),round(ex.max(),3)));EQ+=cur[-1]
V=np.array(V);out=dict(period=lab,minute_level_worst_fall=100*mdd,worst_months=sorted(W,key=lambda z:z[1])[:4],entry_minute_volume_usd=dict(p5=float(np.quantile(V,.05)),p25=float(np.quantile(V,.25)),median=float(np.median(V))),worst_fills=[(a,b,round(100*c,1)) for a,b,c in k.nsmallest(6,'net').assign(z=lambda z:pd.to_datetime(z.ts,unit='ms').astype(str).str[:16])[['sym','z','net']].values.tolist()])
print(json.dumps(out,indent=0));json.dump(out,open(OUT+f'worst_{lab}.json','w'),indent=1)
