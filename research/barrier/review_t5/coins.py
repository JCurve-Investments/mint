from core import *
CO='/tmp/rt5/old/'
def coin(a):
    d=pd.read_csv(CO+a+'.csv',index_col='time',parse_dates=True,low_memory=False).apply(pd.to_numeric,errors='coerce').asfreq('D'); return d
def raw(d):
    """pieces over 7 days, share of supply: N1 = change of S365 less new issue = old coins woken less coins falling asleep"""
    iss=d.SplyCur.diff(7); S=d.SplyCur
    n1=(d.SplyAct1yr.diff(7)-iss)/S; n180=(d.SplyAct180d.diff(7)-iss)/S; n2=(d.SplyAct2yr.diff(7)-iss)/S; m=d.SplyAct7d/S
    return pd.DataFrame(dict(n1=n1,n2=n2,sleep185=(-n180).shift(185),m365=m.shift(365),m=m))
def proxy(d,k):
    q=raw(d)
    if k=='P1': w=q.n1
    if k=='P1b': w=q.n1+q.n2            # both borders
    if k in('P2','P3'):                 # falling asleep today is forecast from coins that fell past 180 days 185 days ago (known then); expanding slope
        cols=['sleep185'] if k=='P2' else ['sleep185','m365']
        z=q[['n1']+cols].dropna(); out=pd.Series(np.nan,z.index); X=np.column_stack([np.ones(len(z)),z[cols]]); y=z.n1.values
        for i in range(365,len(z),30):
            b=np.linalg.lstsq(X[max(0,i-730):i],y[max(0,i-730):i],rcond=None)[0]; out.iloc[i:i+30]=y[i:i+30]-X[i:i+30]@b
        w=out.reindex(d.index)
    return z365(w)
