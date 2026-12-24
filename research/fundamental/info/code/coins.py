"""C2: supply of new coins. Run from /tmp/work/info after fetch_perps.py."""
import sys,json,re,os,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
sys.path.insert(0,'/home/user/mint/research/resolve153'); import res; b=res.b
R='/tmp/e8/raw/fund1_info'; D=pd.Timedelta(days=1); O={}
p=pd.read_parquet(f'{R}/perps.parquet'); f=pd.read_parquet(f'{R}/perp_funding.parquet'); p=p[(p.c>0)]
OUTL={'USDCUSDT','BTCDOMUSDT','DEFIUSDT','BLUEBIRDUSDT','FOOTBALLUSDT','BUSDUSDT','TUSDUSDT','FDUSDUSDT','PAXGUSDT','XAUTUSDT','EURUSDT','USTCUSDT'}
p=p[~p.s.isin(OUTL)]; p['date']=p.date.dt.normalize(); C=p.pivot_table(index='date',columns='s',values='c'); V=p.pivot_table(index='date',columns='s',values='qv'); 
f['d']=(f.date-pd.Timedelta(seconds=60)).dt.normalize(); F=f.groupby(['d','s']).f.sum().unstack().reindex(index=C.index,columns=C.columns).fillna(0)
base=lambda s:re.sub(r'^(1000000|10000|1000|1M)','',s)
sf=f'{R}/spot_first.json'
if not os.path.exists(sf):
    def one(s):
        u="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix="+urllib.parse.quote(f"data/spot/monthly/klines/{base(s)}/1d/")
        for _ in range(5):
            try: x=urllib.request.urlopen(u,timeout=40).read().decode(); k=re.findall(r'-1d-(\d{4}-\d{2})\.zip<',x); return s,(min(k) if k else None)
            except Exception: pass
        return s,'ERR'
    with ThreadPoolExecutor(16) as e: json.dump(dict(e.map(one,C.columns)),open(sf,'w'))
S=json.load(open(sf)); assert 'ERR' not in S.values()
first=pd.Series({s:min(C[s].first_valid_index(),pd.Timestamp(S[s]+'-01') if S[s] else pd.Timestamp('2100')) for s in C})
MV=V.rolling(30,min_periods=20).median(); RET=C/C.shift(1)-1  # no return across a gap: relaunched or renamed tickers
A0,Z='2021-01-01','2025-06-30'
def run(lo=30,hi=365,vol=5e6,weeks=1,late=0,mode='old',fake=None,cost=.0015,win=(A0,Z),detail=False):
    ix=C.index[(C.index>=win[0])&(C.index<=win[1])]; sat=[d for d in ix if d.dayofweek==5][::weeks]; ex={d+D*(1+late):d for d in sat}
    n=C.shape[1]; pos=np.zeros(n); g=[];t=[];cnt=[];sides=[];btc=C.columns.get_loc('BTCUSDT'); Rv=RET.values;Fv=F.values; loc={d:i for i,d in enumerate(C.index)}
    age=lambda d:(d-first).dt.days.reindex(C.columns).values
    for d in ix:
        i=loc[d]; r=np.nan_to_num(Rv[i]); x_s=(pos*(r-Fv[i])); k=x_s.sum(); sides.append((x_s[pos>0].sum(),x_s[pos<0].sum())); pos=pos*(1+r); c=0.
        if d in ex:
            q=ex[d]; j=loc[q]; a=age(q); ok=np.isfinite(C.values[j])&(MV.values[j]>=vol); new=ok&(a>=lo)&(a<=hi); old=ok&(a>max(hi,365))
            if fake is not None: e=np.where(new|old)[0]; m=int(new.sum()); o=e[np.argsort(fake[e])]; new=np.zeros(n,bool); old=new.copy(); new[o[:m]]=True; old[o[m:]]=True
            w=np.zeros(n)
            if new.sum()>=10 and old.sum()>=10:
                w[new]-=1/new.sum()
                if mode=='old': w[old]+=1/old.sum()
                elif mode=='btc': w[btc]+=1
                elif mode=='risk': 
                    B=RET.iloc[max(0,j-89):j+1]; mk=B.values[:,old]; mk=np.nanmean(mk,1); nw=np.nanmean(np.where(np.isfinite(B.values[:,new]),B.values[:,new],np.nan),1); ok2=np.isfinite(mk)&np.isfinite(nw); be=np.cov(nw[ok2],mk[ok2])[0,1]/mk[ok2].var(); w[old]+=np.clip(be,.5,2)/old.sum()
            cnt.append((d,int(new.sum()),int(old.sum()))); c=np.abs(w-pos).sum(); pos=w
        g.append(k); t.append(c)
    g,t=pd.Series(g,ix),pd.Series(t,ix); o=(g,g-t*cost,g-2*t*cost); return (o,cnt,pd.DataFrame(sides,ix,['long','short']),t) if detail else o
def show(o,a=None,z=None):
    y=o[1][a:z]; k=res.sr(y,365); return {i:round(k[i],3) for i in('sr','se','p','lo','hi','n')}|dict(gross_sr=round(res.sr(o[0][a:z])['sr'],3),x2_sr=round(res.sr(o[2][a:z])['sr'],3),pct_year=round(36500*y.mean(),1),vol=round(100*y.std()*365**.5,1),worst_day=round(100*y.min(),1))
T,cnt,sd,t=run(detail=True); O['C2']=show(T); O['C2_info']=dict(symbols=int(C.shape[1]),dead=int((C.apply(lambda x:x.last_valid_index())<pd.Timestamp('2025-06-29')).sum()),mean_new=float(np.mean([c[1] for c in cnt])),mean_old=float(np.mean([c[2] for c in cnt])),first_trade=str(next(c[0] for c in cnt if c[1]>=10 and c[2]>=10))[:10],sides_year=float(t.mean()*365),long_pct_year=36500*float(sd.long.mean()),short_pct_year=36500*float(sd.short.mean()),share_older_on_spot=float(np.mean([bool(S[s]) and pd.Timestamp(S[s]+'-01')<C[s].first_valid_index()-60*D for s in C])))
print(O)
O['C2_years']={str(y):show(T,str(y),str(y)) for y in range(2021,2026)}
O['C2_neighbours']={n:show(run(**k)) for n,k in {'30-180':dict(hi=180),'90-365':dict(lo=90),'30-545':dict(hi=545),'vol 2m':dict(vol=2e6),'vol 20m':dict(vol=2e7),'4-weekly':dict(weeks=4),'one day late':dict(late=1)}.items()}
O['E7']={'against bitcoin':show(run(mode='btc')),'risk matched':show(run(mode='risk'))}
lt=run(late=1)[1]; j=res.judge(*T,lt); a=j.pop('account'); O['C2_money']=j; assert a.index.max()<b.END; a.to_frame('r').to_parquet(f'{R}/C2.parquet')
g=np.random.default_rng(3); X=[run(fake=g.random(C.shape[1]))[1] for _ in range(200)]; s0=np.array([x.mean()/x.std()*365**.5 for x in X]); Y=len(X[0])/365
O['C2_controls']=dict(mean=float(s0.mean()),spread=float(s0.std()),found=float((s0*Y**.5>1.645).mean()),share_beaten=float((s0<O['C2']['sr']).mean()))|{f'planted_{q}':float(np.mean([(s-s0.mean()+q)*Y**.5>1.645 for s in s0])) for q in(.5,1.,1.5,2.)}
json.dump(b.clean(O),open('/home/user/mint/research/fundamental/info/results_coins.json','w'),indent=1)
for k,v in b.clean(O).items(): print(k,v)
