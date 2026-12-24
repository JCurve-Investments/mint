"""(1) FTT in November 2022, outside the 100: what the frozen rule and the deep resting order would have done. (2) Deep resting version, 8%, .1% a coin (10% if all 100 fill): minute-level worst, hedge late, yearly, daily series."""
import calendar;from final import *;from build import one
from t4 import book2
m='2022-11';T=30*1440;t0=calendar.timegm((2022,11,1,0,0,0))*1000;f=RUN+'ftt.npy'
if not os.path.exists(f): np.save(f,one(('FTTUSDT',m,t0,T)))
z=np.load(f);d=load(m);print('FTT minutes',np.isfinite(z[:,3]).sum(),'low/high',np.nanmin(z[:,2]),np.nanmax(z[:,1]))
B=ctx(d);M=market(d);Z=np.full((1,d['Z'].shape[1],10),np.nan,'f4');Z[0,PRE:PRE+T]=z
e=dict(d);e['Z']=Z;e['S']=['FTTUSDT'];B2=dict(of=B['of'],cf=B['cf'],ff=lambda i:ffill(Z[i,:,9].astype('f8')));p=prep(e,0);F=cache(e,0,p,B2,M);O={}
for k in(.05,.08):
    for g,n in(([('br',.25),('dead',-.4)],'gate + living'),([('br',.25)],'gate only'),([],'no gate')):
        r=fills(e,0,p,B2,[('x',1,'half4h',gated(level(p,'A',k,1),gate(e,0,p,F,M,g)))])
        if r is None: print(k,n,'no fills');O[f'FTT {k} {n}']='no fills';continue
        O[f'FTT {k} {n}']=dict(fills=len(r),sum_taker=100*taker(r).sum(),worst_taker=100*taker(r).min(),sum_rest=100*rest(r).sum(),worst_rest=100*rest(r).min());print(k,n,{a:round(b,1) for a,b in O[f'FTT {k} {n}'].items()})
g=get('A0.08|br25live','half4h');S0,E0=pd.Timestamp('2020-01-01'),pd.Timestamp('2025-06-30');k,s,mx=book2(g,rest(g),.001,9.,S0,E0);show('8% resting .1% each, 2020 to June 2025',s,k);print((100*s.groupby(s.index.year).sum()).round(2).to_dict(),'peak',mx)
n5=g.raw-g.btc5-(rest(g)*0+(g.raw-g.btc-rest(g)));k5,s5,_=book2(g,n5,.001,9.,S0,E0);show('  hedge 5 minutes late',s5,k5);kn,sn,_=book2(g,g.raw-(g.raw-g.btc-rest(g))+.0012,.001,9.,S0,E0);show('  no hedge',sn,kn)
O['deep']=dict(stat(s,k),years={str(a):b for a,b in (100*s.groupby(s.index.year).sum()).items()},peak=mx,worst_fills=[(a,str(pd.to_datetime(b,unit='ms'))[:16],round(100*c,1)) for a,b,c in k.nsmallest(5,'n')[['name','ts','n']].values.tolist()]);print(O['deep']['worst_fills'])
s.rename('net').rename_axis('date').to_csv(OUT+'daily_deep_resting_found_late.csv',float_format='%.8f')
mdd=0;W=[]
k['m']=pd.to_datetime(k.ts,unit='ms').dt.strftime('%Y-%m')
for m,q in k.groupby('m'):
    d=load(m);ix={a:i for i,a in enumerate(d['S'])};bo=ffill(d['Z'][ix['BTCUSDT'],:,0]);T=d['Z'].shape[1];cur=np.zeros(T)
    for r in q.itertuples():
        i=ix[r.name];t=(r.ts-d['t0'])//60000;x=min((r.tx-d['t0'])//60000,T-1);lo=ffill(d['Z'][i,t:x+1,3]);c=lo/r.e-1-(bo[t:x+1]/bo[min(t+1,x)]-1)*(np.arange(x+1-t)>0);c[-1]=r.n;cur[t:x+1]+=.001*c;cur[x+1:]+=.001*r.n
    W.append((round(100*(cur-np.maximum.accumulate(cur)).min(),2),m))
print('worst fall inside a month at minute closes',sorted(W)[:5]);O['deep']['minute_worst']=sorted(W)[:5];json.dump(O,open(OUT+'late.json','w'),indent=1,default=float)
