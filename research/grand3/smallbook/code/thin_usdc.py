"""One coin of cash: thin orders in USDC pairs only (20 orders move among USDC pairs), dollars a day by account size, with the gate shut. July 2024 on (enough USDC pairs). Same rule and fills as thinpairs; nothing re-priced."""
import sys,os;sys.dont_write_bytecode=True;T='/home/user/w/r/research/grand3/thinpairs/code';sys.path.insert(0,T);os.chdir(T)
import dyn,scan
from dyn import *
M='/home/user/w/run/r3/smallbook/min/';scan.D=M;dyn.D=M   # minute files were deleted by the team; built again here month by month, then removed
OUT='/home/user/w/r/research/grand3/smallbook/out/';z=pd.concat([pd.read_parquet(f'{D}fills_{t}.parquet') for t in('confirm','design')]);R=[];J=[]
W='/home/user/w/run/r3/smallbook/'
for m in ([str(p) for p in pd.period_range('2024-07','2025-06',freq='M')][int(sys.argv[1])::2] if sys.argv[1]!='sum' else []):
    scan.month(m,True) if not os.path.exists(M+f'min_{m}.npz') else 0;nm,X,live,br=feats(m);os.remove(M+f'min_{m}.npz');k=np.array([p.endswith('USDC') for p in nm]);S=np.where(live&k[:,None],X['r60']*X['dev1d'],-np.inf);n=float((live&k[:,None])[:,1440:].sum(0).mean());g=z[z.m==m].copy();i,j=at(g,nm,m);ok=(i>=0)&(j>=1440)&(j<S.shape[1]);g=g[ok];i,j=i[ok],j[ok]
    cut=np.maximum(np.partition(S,-20,axis=0)[-20],1e-12);g['u20']=S[i,j]>=cut[j];g[g.u20].to_parquet(W+f'u20_{m}.parquet');J.append((m,round(n,1)));print(m,round(n),int(g.u20.sum()),flush=True)
if sys.argv[1]!='sum': sys.exit()
import glob;r=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(W+'u20_*.parquet'))]);d=pd.to_datetime(r.t//86400*86400,unit='s');IX=pd.date_range('2024-07-01','2025-06-30');o={}
for A in(5000,10000,25000,50000,100000,250000):
    for pot in(.05,.10):
        x=np.minimum(pot*A/20,.5*r.under)*r.net/100
        for n,k in(('all',np.ones(len(r),bool)),('shut',~r.gate.values)): o[f'{n}_{int(100*pot)}_{A}']=x[k].groupby(d[k]).sum().reindex(IX,fill_value=0.)
o=pd.DataFrame(o);o.rename_axis('date').to_csv(OUT+'thin_usdc_daily.csv',float_format='%.4f');y=o['2024-07':]
for c in o: A=int(c.split('_')[2]);print(c,'points a year since July 2024',round(100*y[c].sum()/A,2),'median month',round(100*12*y[c].resample('MS').sum().median()/A,2))
