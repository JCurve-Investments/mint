"""Does a move of USDT itself make the profit on USDT pairs? USDC or BUSD against USDT, minute bars of the fill days."""
import sys;sys.path.insert(0,'/home/user/w/r/research/grand3/review/crash')
from stats import *
import io,zipfile,urllib.request
r=fills('c','C').copy();r['day']=r.date.dt.strftime('%Y-%m-%d');X={}
for d in sorted(set(r.day)|{str(x.date()) for x in pd.to_datetime(r.tx*60,unit='s')}):
    s='BUSDUSDT' if d<'2023-03-12' else 'USDCUSDT'
    try: z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f'https://data.binance.vision/data/spot/daily/klines/{s}/1m/{s}-1m-{d}.zip',timeout=60).read()));q=pd.read_csv(z.open(z.namelist()[0]),header=None)
    except Exception as e: print(d,e);continue
    t=q[0].values;t=t//1000 if t[0]>1e14 else t;X.update(zip((t//60000).tolist(),q[4].tolist()))
r['a']=[X.get(int(t),np.nan) for t in r.t];r['b']=[X.get(int(t)-1,np.nan) for t in r.tx];k=r.a.notna()&r.b.notna();adj=r.a/r.b*(r.px/r.e)-1-r.cost      # profit measured in the other dollar
print('fills with a rate',int(k.sum()),'of',len(r));print('net in USDT',round(100*r.net[k].mean(),3),'net in the other dollar',round(100*adj[k].mean(),3),'points',round(100*(r.w*r.net)[k].sum()/Y,3),round(100*(r.w*adj)[k].sum()/Y,3));m=(r.a/r.b-1);print('rate move during the hold: median',round(100*m.median(),4),'largest',(100*m.abs().nlargest(5)).round(2).to_dict())
q=r[r.date.between('2022-05-09','2022-05-14')];print('LUNA week: points',round(100*(q.w*q.net).sum()/Y,3),len(q))
