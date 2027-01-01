from coins import *
d=coin('btc'); s=obm('supply_btc'); W=zlog(obm('spent_value_ge365d_btc'),s); lvl=z365(obm('spent_value_ge365d_btc').rolling(7).sum()/s)
for k in('P1','P1b','P2','P3'):
    x=proxy(d,k)
    for a,b in(('2013','2018'),('2019','2022-06')):
        q=pd.concat([W,lvl,x],axis=1).loc[a:b].dropna(); print(k,a,b,len(q),q.corr('spearman').iloc[:2,2].round(3).tolist())
# identity check at one day: woken = dS1 - issue + falling asleep >= dS1 - issue
o=obm('spent_value_ge365d_btc'); n=(d.SplyAct1yr.diff()-d.SplyCur.diff()); q=pd.concat([o,n],axis=1).loc['2013':'2022-06'].dropna(); print('share of days old spent >= net change',(q.iloc[:,0]>=q.iloc[:,1]-1).mean(), q.corr('spearman').iloc[0,1])
# revisions: same dates in the January 2022 file, and when the day was complete
import subprocess,io
t=subprocess.run(['git','-C','/tmp/rt5/cmrepo','show','refs/pull/2/head:csv/btc.csv'],capture_output=True,text=True).stdout
e=pd.read_csv(io.StringIO(t),index_col='time',parse_dates=True,low_memory=False); g=(e.SplyAct1yr/d.SplyAct1yr-1).dropna(); print('BTC one-year supply, Jan against Jun 2022 file: max gap',g.abs().max(),'days changed',(g.abs()>1e-9).sum(),len(g))
c=pd.to_numeric(d.AssetEODCompletionTime,errors='coerce').dropna(); lag=(c-(c.index.as_unit('s').astype('int64')+86400))/3600; print('hours from day end to figure complete',lag.loc['2020':].describe().round(2).to_dict())
