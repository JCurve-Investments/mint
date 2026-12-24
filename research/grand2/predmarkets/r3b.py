import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from r3 import *
import port
def frozenR3(t,L=2): f=ruleR3(t,L); return f[~f['cat'].isin(['Financials','Crypto'])].copy()
def report(which,LL=(1,2,3,4)):
    t=cached(which); R=[]
    for L in LL:
        f=frozenR3(t,L);n=f.g-mfee(f.q,f.ts)
        s=stat(n,f.stake,f.day,f.event); r=dict(L=L,bets=s['bets'],days=s['days'],events=s['events'],won=100*(~f.win).mean(),net_c=n.mean(),se=s['se']*L/100)
        for cap in(20,100,1000):
            w=np.minimum(f['size'],cap);m,e,_=cl(n,w,f.day);r|={f'c_cap{cap}':m,f'se{cap}':e,f'usd{cap}':(n*w).sum()/100}
        d=(n*np.minimum(f['size'],100)).groupby(f.day).sum().sort_values(ascending=False)/100; r['usd100_less5days']=d.iloc[5:].sum(); R.append(r)
        if L==2:
            print(f.assign(n=n).groupby(f.close.dt.year).n.agg(['size','mean','sem']).round(2).to_string()); a=f.assign(n=n); a['h']=(a.ts-a.t0).dt.total_seconds()/3600
            print(a.groupby(pd.cut(a.h,[0,.5,2,6,24,96,1e5]))['n'].agg(['size','mean','sem']).round(2).to_string());print(a.groupby(pd.cut(a.hrs,[0,1,3,6,12,24,72,1e5]))['n'].agg(['size','mean','sem']).round(2).to_string());print(a.groupby('yes').n.agg(['size','mean','sem']).round(2).to_string())
            print('last price before the fill window:'); 
            A,B=('2021-07-12','2024-06-30') if which=='design' else ('2024-07-01','2025-06-30'); Q=[]
            for A0 in(10000,100000):
                for cap in(100,1000):
                    z=pd.DataFrame(dict(ts=f.ts,close=f.close,event=f.event.astype(str),cat=f['cat'].astype(str),stake=f.stake,g=n,size=np.minimum(f['size'],cap),c=f.q)); s,i=port.run(z,A0,feemult=0); Q.append(dict(account=A0,cap=cap,**port.summary(s,A0,A,B,i)))
                    if A0==10000 and cap==1000: s.reindex(pd.date_range(A,B),fill_value=0.).rename_axis('date').rename('pnl_per_10000').to_csv(__file__.rsplit('/',1)[0]+f'/out/r3_daily_{which}.csv',float_format='%.2f')
            Q=pd.DataFrame(Q);print(Q.round(2).to_string(index=False));Q.to_csv(__file__.rsplit('/',1)[0]+f'/out/r3_account_{which}.csv',index=False,float_format='%.3f')
    R=pd.DataFrame(R);print(R.round(2).to_string(index=False));R.to_csv(__file__.rsplit('/',1)[0]+f'/out/r3_frozen_{which}.csv',index=False,float_format='%.3f')
if __name__=='__main__': pd.set_option('display.width',250); report(sys.argv[1])
