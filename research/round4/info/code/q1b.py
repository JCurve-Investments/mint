"""Question 1, second cycle (after the first look, description): is the clue only too noisy? usage: q1b.py"""
from q1 import *
K=sorted(s for s in UNI['kraken'] if os.path.exists(D+f'kr/{s}.parquet'));LQ=liqs(K);O.clear()
W=panel(K+['BTCUSDT']);c=W['c'];LQ['px']=c.stack().reindex(pd.MultiIndex.from_arrays([LQ.t,LQ.s])).values;LQ['f']=np.where(LQ.s.str.startswith('1000'),.001,1.);LQ['a']=LQ.lq*LQ.px*LQ.f;LQ['b']=LQ.tv*LQ.px*LQ.f
g=LQ.groupby('t')[['a','b']].sum();mk=(g.a/g.b).rename('mshare')
L=pd.read_parquet('/tmp/e8/raw/income/liq.parquet');L=L[L.side=='SELL'].copy();L['usd']=L.n*np.where(L.s=='BTC',100,10);cm=L.groupby('h').usd.sum();qa=W['qv'].sum(axis=1);cms=(cm/qa).reindex(np.arange(L.h.min(),L.h.max())).fillna(0).rename('cmshare')
for nm,dl in(('no delay',0),('one hour late',1)):
    e=events(K,dl,24);e=e[~e.s.map(base).isin(OLD)].merge(LQ[['t','s','share']],on=['t','s'],how='left').merge(mk,left_on='t',right_index=True,how='left').merge(cms,left_on='t',right_index=True,how='left').reset_index(drop=True)
    slope(e,e.mshare,'yraw',tag='forced share of the whole market, own return, '+nm);slope(e,e.mshare,'y',tag='forced share of the whole market, less the median coin, '+nm);slope(e,e.cmshare,'yraw',tag='coin-margined share of the whole market, own return, '+nm)
    slope(e,(rk(e.mshare)+pd.Series(rk(e.cmshare),e.index)).where(e.cmshare.notna()&e.mshare.notna()),'yraw',tag='both sources together, own return, '+nm)
    b=e[e.fall<np.log(.92)];slope(b,b.share,'yraw',tag='falls over 8%, own return, '+nm)
m=mk.to_frame().join(cms,how='inner');h=m.index.isin(e.t.unique());O['agreement of the two sources']=dict(all_hours=float(m.corr('spearman').iloc[0,1]),event_hours=float(m[h].corr('spearman').iloc[0,1]),n=int(h.sum()));print(O['agreement of the two sources'])
# path after the event: more forced third against less forced third, in swings, by hour
P={}
for hold in(1,2,4,8,12,24,48,72):
    e=events(K,0,hold);e=e[~e.s.map(base).isin(OLD)].merge(LQ[['t','s','share']],on=['t','s'],how='left').merge(mk,left_on='t',right_index=True,how='left').reset_index(drop=True);e['u']=(e.R/e.sd/24**.5*100*0+e.R*100);r=slope(e,e.mshare,'u');P[hold]=[r['slope'],r['err'],float(e.R.mean()*100)]
O['return in %, most forced less least forced, start at the hour end, by hours held']=P;print({k:np.round(v,2).tolist() for k,v in P.items()});save('q1b.json',O)
