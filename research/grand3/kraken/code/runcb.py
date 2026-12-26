"""Coinbase minute bars already held (100 busiest days since 2018), days among our 60, coins of the Binance top 100 that Coinbase had. Exploration only."""
import glob
from eng import *
from runk import chains
J=json.load(open('../out/days.json'));P={}
for q in ('/home/user/w/data/r2/forced2/cb/','/home/user/w/data/r3/crash/cb/'):
    for f in glob.glob(q+'*.parquet'): P[os.path.basename(f)[:10]]=f
have=[d for d in J['gate'] if d in P];print('days held',len(have));R=[]
for ch in chains(have):
    x=pd.concat([pd.read_parquet(P[d]) for d in ch]).drop_duplicates(['sym','ts']);S=sorted(x.sym.unique());b0=int(pd.Timestamp(ch[0]).value//10**9//60)-200;T=1440*((pd.Timestamp(ch[-1])-pd.Timestamp(ch[0])).days+1)+800;Z=np.full((len(S),T,5),np.nan)
    m=(x.ts//60-b0).astype(int);ok=(m>=0)&(m<T);x=x[ok];Z[x.sym.map({s:i for i,s in enumerate(S)}).values,m[ok].values]=np.c_[x.o,x.h,x.l,x.c,x.v*x.c]
    g=np.zeros(T,bool)
    for d in ch: g[np.array(J['gate'][d])-b0]=1
    Y,z0,src=bin_month(ch[0][:7],S);dn=downscreen(Y);a=b0-z0;o=np.zeros((len(S),T),bool);hi=min(a+T,dn.shape[1]);o[:,max(0,-a):hi-a]=dn[:,max(0,a):hi]
    for r in run(Bars(Z,b0),g,o): r.update(sym=S[r['i']],t=b0+r['m'],ncoins=len(S),usd=float(Z[r['i'],r['m'],4]));R.append(r)
r=pd.DataFrame(R);r['date']=pd.to_datetime(r.t*60,unit='s').dt.floor('D');r['raw']=r.px/r.e-1;r.to_parquet(D+'fills_cb.parquet');json.dump(sorted(have),open('../out/cb_days_used.json','w'));print(r.groupby('form').agg(n=('raw','size'),raw=('raw','mean'),coins=('ncoins','median')))
