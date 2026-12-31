import subprocess,json,os; from t3 import *
for k in 'GDX SLV USO UNG QQQ IWM EEM IAU'.split():
    f=f'/tmp/bk/flows/y_{k}.json'
    if not os.path.exists(f): subprocess.run(['curl','-sf','-A','Mozilla/5.0','-o',f,f'https://query1.finance.yahoo.com/v8/finance/chart/{k}?period1=946684800&period2=1751327999&interval=1d&events=div'])
P={}
for k in 'GDX SLV USO UNG QQQ IWM EEM IAU'.split():
    j=json.load(open(f'/tmp/bk/flows/y_{k}.json'))['chart']['result'][0]; q=j['indicators']['quote'][0]; y=pd.DataFrame(dict(o=q['open'],c=q['close'],adj=j['indicators']['adjclose'][0]['adjclose']),index=pd.to_datetime(j['timestamp'],unit='s').normalize()).astype(float); P[k]=y[(y.index<'2025-07-01')&(y.index>='2006-01-01')].dropna()
R={k:G(v)['2009':] for k,v in P.items()}
for k,r in R.items(): print(k,len(r),'night',m(r.rev),'next day',m(r.rev2),'gap kept',m(r.gap),'big: night',m(r.rev[r.z.abs()>1.5]))
print('RESERVE PANEL at 1%% swing: night %s next day %s gap kept %s big night %s big day %s'%tuple(m(z) for z in (panel(R),panel(R,'rev2'),panel(R,'gap'),panel(R,'rev',lambda r:r.z.abs()>1.5),panel(R,'rev2',lambda r:r.z.abs()>1.5))))
