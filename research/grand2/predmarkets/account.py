"""Accounts from the frozen rules. usage: account.py design|late"""
import sys,json;sys.path.insert(0,__file__.rsplit('/',1)[0])
from frozen import *
import port
which=sys.argv[1]; t=cached(which); o=rules(t); H=__file__.rsplit('/',1)[0]
def fmt(k,v):
    mk=k[0]=='M' or k[:2]=='R2'; sz='touch' if 'touch' in k else 'strict' if mk else 'size'
    return pd.DataFrame(dict(ts=v.ts+(pd.Timedelta(0)),close=v.close,event=v.event.astype(str),cat=v.cat.astype(str),stake=v.stake,g=v.g,size=v[sz],c=v.q if mk else v.c2,mk=mk))
F={k:fmt(k,v) for k,v in o.items()}
def both(ks): return pd.concat([F[k] for k in ks])
sets={'T + M strict':['T','M strict'],'T + M touch':['T','M touch'],'all, touch':['T','M touch','R1 taker buys NO at 50-64','R2 slow, touch'],'all, strict':['T','M strict','R1 taker buys NO at 50-64','R2 slow, strict']}
a,b=('2021-07-12','2024-06-30') if which=='design' else ('2024-07-01','2025-06-30'); R=[]
for nm,ks in sets.items():
    f=both(ks).drop_duplicates(['ts','event','stake','c'])
    for A0 in(10000,100000):
        for fee in('real','stress'):
            # maker rows pay the maker fee, taker rows the taker fee: fold the fee into g, size-blind, then add the cent rounding of about half a cent an order
            z=f.copy(); m=1 if fee=='real' else 2; z['g']=z.g-np.where(z.mk,(mfee(z.c,z.ts) if fee=='real' else mfee(z.c,None,True)),tfee(z.c)*m)-np.where(z.mk|(fee=='real'),0,1.)
            s,i=port.run(z,A0,fee='maker',feemult=0); q=port.summary(s,A0,a,b,i); R.append(dict(book=nm,account=A0,fee=fee,**q))
            if A0==10000 and fee=='real' and nm=='T + M strict': 
                s=s.reindex(pd.date_range(a,b),fill_value=0.); s.rename_axis('date').rename('pnl_per_10000').to_csv(H+('/out/account_daily_late.csv' if which=='late' else '/out/account_daily_design.csv'),float_format='%.2f')
R=pd.DataFrame(R); R.to_csv(H+f'/out/account_{which}.csv',index=False,float_format='%.3f'); pd.set_option('display.width',250); print(R.round(2).to_string(index=False))
