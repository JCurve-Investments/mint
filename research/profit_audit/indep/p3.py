from ledger import *
px,_=btc_hourly(); d,B=published(px,parts=True); G=gold_book(); res={}
f=funding(); fd=f.groupby(f.index.normalize()).sum()
def pr(n,T):
    print('\n##',n)
    for k,v in T.items(): print('  ',k,[round(float(x),2) for x in v] if isinstance(v,list) else round(float(v),4))
for m in('daily','monthly','rule'):
    T,O,Dd=ledger(px,m,B,G); pr(m,T); res[m]=T
    O.to_csv('orders.csv' if m=='daily' else f'orders_{m}.csv',index=False); Dd.to_csv(f'equity_{m}.csv')
x=d.loc[W1[0]:W1[1]]; print('published from Jan 2',stat(x.iloc[1:].total)); 
T,_,_=ledger(px,'daily',B,G,bfee=0,bslip=0,imp=0,gfee=0,gslip=0); print('daily ledger, zero cost',T['cagr'],T['end_equity'])
y=x.copy(); 
z=published(px,bcost=(0,0,0),gold=gold_book(cost=(0,0,0))).loc[W1[0]:W1[1]]; print('published zero cost',stat(z.total))
import json as J; J.dump({'ledgers':res,'published_flat3':{w[0]:{c:stat(d.loc[w[0]:w[1]][c]) for c in('total','btc','carry','gold')} for w in(W1,W2)}},open('results.json','w'),default=float,indent=1)
o=d.loc['2016-01-01':'2025-06-30'][['btc','carry','gold','total']]; o.to_csv('series.csv',index_label='date')
