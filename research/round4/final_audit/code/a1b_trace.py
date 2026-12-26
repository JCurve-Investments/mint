"""Tracing after the blind numbers were saved: one change at a time."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final_audit/code'); import a1_past as a, pandas as pd, json, numpy as np
W=lambda x:x[x.index<=pd.Timestamp('2025-06-26')]; O={}
def show(n):
    a.Wm,a.Vb=a.btc_books(False); a.W2,_=a.btc_books(True); a.P=a.hc.reindex(a.ix).ffill()
    r={}
    r['refined']=a.refined(a.Wm,'2020-01-01')[0]; m=a.refined(a.W2,'2020-01-01')[0]; r['full']=a.refined(a.W2,'2020-01-01',True)[0]
    b=(a.TB-.0025)/365; r['rival']=.58*m+.42*b.reindex(m.index); f=a.fundtrend('2020-01-01'); r['core']=.6*f+.2*a.resv.reindex(f.index).fillna(0)+a.crash.reindex(f.index).fillna(0)+.1*b.reindex(f.index)
    O[n]={k:[round(a.st(W(x))[q],2) for q in('ret','fall','worst_day')] for k,x in r.items()}; print(n,O[n]); return r
show('blind: Coinbase, gold signal with fee put back')
raw=a.gold_book(a.g)[0]; a.Wg=raw; a.GW=a.at_midnight(raw); show('+ gold signal from the raw fund price')
b=a.cut(pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True)).close; b.index=b.index.floor('h')+pd.Timedelta(hours=1); b=b[~b.index.duplicated(keep='last')]
a.hc=pd.concat([a.hc[a.hc.index<b.index[0]],b]).resample('1h').last().ffill(); r=show('+ Binance prices from August 2017')
F=pd.read_csv('/home/user/mint/research/round4/final/out/daily.csv',index_col=0,parse_dates=True)
for k,c in {'refined':'Refined Best MINT','full':'Full trend + crash orders','core':'Refined CORE, no insurance fund','rival':'Rival: smaller refined MINT + 200-day'}.items():
    x=r[k].reindex(F.index); O['link '+k]=float(np.corrcoef(x,F[c])[0,1]); print(k,O['link '+k])
json.dump(O,open(a.O+'past_trace.json','w'),indent=1)
