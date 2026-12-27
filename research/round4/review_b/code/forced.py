# Claim 4, Q1 of info rebuilt from the written rule: does the forced share of a fall tell a rebound?
import glob,os,json,numpy as np,pandas as pd,urllib.request
K='/tmp/e8/raw/r4_info/'; O=['BTC','ETH','SOL','XRP','ADA','DOGE','LTC','LINK','BCH','AVAX','DOT','BNB']
kr={os.path.basename(f)[:-8]:pd.read_parquet(f) for f in glob.glob(K+'kr/*.parquet')}; H={}
for f in glob.glob(K+'k1h/*.parquet'):
    s=os.path.basename(f)[:-8]; d=pd.read_parquet(f).drop_duplicates('t').set_index('t').sort_index(); assert d.index.max()<pd.Timestamp('2025-07-01').value//10**9//3600; H[s]=d.reindex(range(d.index[0],d.index[-1]+1))
for z in kr.values(): z.index=z.index//3600
# spot check of the raw files against the public source
def api(s,a,b): return json.load(urllib.request.urlopen(f'https://futures.kraken.com/api/charts/v1/analytics/{s}/liquidation-volume?since={a}&to={b}&interval=3600',timeout=60))
try:
    r=api('PF_PEPEUSD',1711929600,1712534400)['result']; q=pd.Series(np.array(r['data'],float).ravel(),np.array(r['timestamp'])//3600); w=kr['1000PEPEUSDT']['liquidation-volume'].reindex(q.index); print('api check link',q.corr(w),'ratio',(q.sum()/w.sum()))
except Exception as e: print('api check failed',repr(e)[:200])
R1=pd.DataFrame({s:np.log(d.c).diff() for s,d in H.items()}); med=R1.median(axis=1); btc=R1.get('BTCUSDT',med)
# clock check
print('clock: link of log volumes at shifts -1,0,1',[np.mean([np.corrcoef(*np.log1p(pd.concat([kr[s]['trade-volume'],H[s].v.shift(k) if 'v' in H[s] else (H[s].qv/H[s].c).shift(k)],axis=1).dropna().values.T))[0,1] for s in list(kr)[:15] if s in H]).round(3) for k in (-1,0,1)])
E=[]
for s,z in kr.items():
    if s not in H: continue
    d=H[s]; r=R1[s].reindex(d.index); sw=r.shift().rolling(720,min_periods=500).std(); ev=(r< -3*sw)&(d.c/d.o-1< -.02); p=ev.rolling(24).sum().shift().fillna(0); ev&=p==0
    lr=lambda k:np.log(d.o.shift(-k)); f=lambda a,b,x=None:np.log(d.o.shift(-b)/d.o.shift(-a)); cm=med.cumsum()
    base=dict(fall=r/sw,prev=np.log(d.o/d.o.shift(24))/sw/24**.5,med=med.reindex(d.index)/sw,btc=btc.reindex(d.index)/sw,vol=np.log(d.qv/d.qv.shift().rolling(168).mean()),sw=np.log(sw),tk=(d.tb/d.qv if d.tb.median()<d.qv.median()*1.5 else d.tb),size=np.log(d.qv.shift().rolling(168).mean()))
    x=pd.DataFrame(base); x['clue']=(z['liquidation-volume']/z['trade-volume'].where(z['trade-volume']>0)).reindex(d.index)
    m=lambda a,b:(cm.shift(-(b-1))-cm.shift(-(a-1))).reindex(d.index)
    for nm,a,b in (('y',2,26),('y0',1,25),('y4',2,6),('y72',2,74)):
        g=f(a,b); x[nm]=((g-m(a,b))/sw/(b-a)**.5).clip(-5,5); x[nm+'r']=np.exp(g)-1
    x=x[ev]; x['s']=s; E.append(x)
E=pd.concat(E).replace([np.inf,-np.inf],np.nan); E['day']=E.index//24; E['old']=E.s.str.replace('USDT','').isin(O)
X=['fall','prev','med','btc','vol','sw','tk','size']
def slope(e,y='y',plant=0,seed=0,shuffle=False):
    e=e.dropna(subset=X+['clue',y]).copy(); c=e.clue.values
    if shuffle: c=np.random.default_rng(seed).permutation(c)
    k=pd.Series(c).rank(pct=True).values; Y=e[y].values+plant*k; A=np.c_[np.ones(len(e)),k,((e[X]-e[X].mean())/e[X].std()).clip(-5,5).values]; I=np.linalg.inv(A.T@A); b=I@A.T@Y; u=(Y-A@b)[:,None]*A; g=pd.DataFrame(u).groupby(e.day.values).sum().values; se=np.sqrt(np.diag(I@g.T@g@I)); return b[1],se[1],len(e),e.day.nunique()
P=lambda t:'%.3f (%.3f) n=%d days=%d'%t
new=E[~E.old]; print('coins',new.s.nunique(),'falls',len(new),'with Kraken trades',int(new.clue.notna().sum()),'with any forced',float((new.clue>0).mean()))
print('MAIN',P(slope(new)),'| no delay',P(slope(new,'y0')),'| 4h',P(slope(new,'y4')),'| 72h',P(slope(new,'y72')),'| old coins',P(slope(E[E.old])))
rg=np.random.default_rng(7); pick=rg.choice(sorted(new.s.unique()),30,replace=False); print('30 coins drawn',P(slope(new[new.s.isin(pick)])))
print('only events with forced volume',P(slope(new[new.clue>0]))); print('planted .15',P(slope(new,plant=.15)),'shuffled mean',np.mean([slope(new,shuffle=True,seed=i)[0] for i in range(50)]).round(3),'sd',np.std([slope(new,shuffle=True,seed=i)[0] for i in range(50)]).round(3))
e=new.dropna(subset=['clue','yr']+X); b,se,_,_=slope(new); sw=(np.exp(e.sw)*24**.5).median(); print('one unit of the slope is %.1f%% on a trade; 95%% top end %.2f%%; top third against rest: at most %.2f%%'%(100*sw,100*sw*(b+1.96*se),100*sw*(b+1.96*se)*.5))
t=e.clue.expanding(200).quantile(2/3); e=e.sort_index(); t=e.clue.expanding(200).quantile(2/3).shift(); up=e.clue>t; ok=t.notna()
def c(m,y): q=e[m&ok].dropna(subset=[y]); x=q[y].values-.003; g=pd.Series(x-x.mean()).groupby(q.day.values).sum(); return '%.2f%% (%.2f) n=%d'%(100*x.mean(),100*np.sqrt((g**2).sum())/len(x),len(x))
def df(y,m,w):
    q=e[ok].dropna(subset=[y]); k=m[ok].reindex(q.index) if 0 else m[ok.values if hasattr(ok,'values') else ok][e[ok][y].notna().values]; A=np.c_[np.ones(len(q)),k.values.astype(float)]; Y=q[y].values; I=np.linalg.inv(A.T@A); b=I@A.T@Y; g=pd.DataFrame((Y-A@b)[:,None]*A).groupby(q.day.values).sum().values; return '%.2f%% (%.2f)'%(100*b[1],100*np.sqrt((I@g.T@g@I)[1,1]))
print('buy after most forced third 24h',c(up,'yr'),'rest',c(~up,'yr'),'difference',df('yr',up,0),'| 72h',c(up,'y72r'),'rest',c(~up,'y72r'),'difference',df('y72r',up,0))
