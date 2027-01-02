"""Checks without any later return: volume and taker side against Binance's own day file; Binance classes against who2's Coinbase sample."""
import sys; sys.path[:0]=['/home/user/mint/research/solve/tape','/home/user/mint/research/solve/who2']
from tab import *; import zipfile
a=hours('BTCUSDT'); d=pd.to_datetime(a['h']//24,unit='D')
for m in('2019-06','2024-03'):
    k=pd.read_csv(zipfile.ZipFile(f'/tmp/tape/chk/k{m}.zip').open(f'BTCUSDT-1d-{m}.csv'),header=None); w=(d.strftime('%Y-%m')==m); g=pd.DataFrame(dict(tot=a['q'][w].sum((1,2)),buy=a['q'][w][:,1].sum(1))).groupby(d[w]).sum(); print(m,'largest gap in day volume %.1e'%abs(g.tot.values/k[5].values-1).max(),'in bought volume %.1e'%abs(g.buy.values/k[9].values-1).max())
H,q=classes(a); D=daily(H,q); import p4
T=p4.table(); 
for n in 'LSA':
    for k in 'vn':
        for w in(1,7,30): 
            r=pd.concat([I(D,n,k,w),p4.I(T,n,k=w)],axis=1).dropna(); print(n,k,w,'Binance with Coinbase %.2f'%r.corr('spearman').iloc[0,1],'changes %.2f'%r.diff().corr('spearman').iloc[0,1],end=' | ')
    print()
print('clue by count with Coinbase clue %.2f'%pd.concat([clue(D,'n'),p4.L(T)],axis=1).dropna().corr('spearman').iloc[0,1])
