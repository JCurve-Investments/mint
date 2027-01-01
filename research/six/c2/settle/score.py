import hd,numpy as np,pandas as pd
d=pd.read_parquet('/tmp/g7/old/raw.parquet')[:'2009-03-13 23:59']; d.index=d.index.tz_localize('Europe/Berlin',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC').tz_localize(None).as_unit('ns'); d=d[~d.index.duplicated()].sort_index()
D=pd.bdate_range('2004-06-11','2009-03-13')
def tr(x,D,t):
    f=lambda o:(lambda v:hd.at(x,D+pd.Timedelta(days=(t+o)//1440),((t+o)%1440)//60,(t+o)%60).set_axis(D))(0)
    C,s,e=f(0),f(-31),f(-30); L=C.dropna(); pv=L.shift(1).reindex(D); dd=pd.Series(L.index,L.index).shift(1).reindex(D); pv=pv.where((D.to_series()-dd).dt.days<=5)
    T=pd.DataFrame(dict(sig=1e4*np.log(s/pv),ret=1e4*np.log(C/e))).dropna(); T['ss']=(T.sig**2).rolling(60,min_periods=40).mean().shift(1)**.5; T=T.dropna(); w=T.sig.abs()>=2*T.ss; return (np.sign(T.sig)*T.ret)[w],(w.sum(),len(T))
def er(y): g=(y-y.mean()).groupby(y.index.to_period('M')).sum(); return max(y.std()/len(y)**.5,(g**2).sum()**.5/len(y))
if __name__=='__main__':
    y,n=tr(d,D,810); m,e=y.mean(),er(y); print(f'TEST 2004-09: {n[0]} of {n[1]} days, {m:+.2f} bp ({e:.2f}), after 2: {m-2:+.2f}, after 4: {m-4:+.2f}:','PASS' if m>2*e and m>2 else 'DEAD' if m<=2 else 'CANNOT TELL'); print('by year',y.groupby(y.index.year).agg(['mean','size']).round(1).T.to_string()); a=y.sort_values(ascending=False); print('median',round(a.median(),1),'won',round((a>0).mean(),2),'without best 3',round(a[3:].mean(),1),'without best and worst 3',round(a[3:-3].mean(),1))
    R=[]
    for k in range(48):
        t=30*k
        try: z,q=tr(d,D,t)
        except Exception: continue
        if q[1]>700 and len(z)>25: R.append((z.mean(),z.mean()/er(z),f'{t//60:02d}:{t%60:02d}'))
    R.sort(reverse=True); print(len(R),'clocks; rank by mean',[r[2] for r in R].index('13:30')+1,'top',[(r[2],round(r[0],1),round(r[1],1)) for r in R[:5]])
    x=hd.load('xagusd'); S,q=tr(x,pd.bdate_range('2009-03-16','2025-03-21'),805); print('silver 13:25, 2009-25',len(S),round(S.mean(),2),round(er(S),2),'cost 4')
