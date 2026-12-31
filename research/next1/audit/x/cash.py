"""Cheaper gold in fused MINT's real layout: which dollars stand at an exchange in the evening? (exec_capital/daily_ledger.csv)"""
import os,sys; sys.dont_write_bytecode=True; os.chdir('/home/user/mint/research/bottle2/review'); sys.path.insert(0,'.'); from s2rev import *
L=pd.read_csv('/home/user/mint/research/institute/exec_capital/daily_ledger.csv',index_col=0,parse_dates=True)
for ex,fee in(('bin',.001),('bin',.0025)):
    O=load(ex); x=signal(O); r,s,tr,_=run(O,x,fee=fee,fund=.0005); q=L.reindex(O.index,method='ffill'); need=.5*tr.w.values
    for nm,av in(('all idle dollars at the exchange (as in the report)',None),('crash dollars and spare exchange dollars',q.crash_dollars+q.exch_dollars_plus),('spare exchange dollars only',q.exch_dollars_plus)):
        if av is None: k=np.ones(len(tr))
        else: k=np.minimum(need,.95*np.array([av.iloc[i] for i in tr.i]))/need
        g=r*0
        for (i,o),kk in zip(tr[['i','out']].values.astype(int),k): a,b=O.index[i],O.index[o]; g.loc[a:b]=r.loc[a:b]*kk
        a,b=summ(g); print(ex,fee,nm,'| share of need %.0f%% | gain on MINT %.2f (%.2f)'%(100*k.mean(),a/2,b/2))
    print('token wanted, share of the account: mean %.2f, most %.2f; T-bills then %.2f'%(need.mean(),need.max(),q.tbills.reindex(O.index).iloc[tr.i].mean()))
c=L.pnl_crash; d=pd.read_csv('../cheaper_gold_daily.csv',index_col=0,parse_dates=True).iloc[:,0]; on=(d!=0); m=c.reindex(d.index); print('crash income per year on token days %.2f, share of crash income falling on token days %.0f%%, share of days %.0f%%'%(36500*m[on].mean(),100*m[on].sum()/m.sum(),100*on.mean()))
