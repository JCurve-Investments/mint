"""Diagnostics after the look: how many independent outcomes stand behind M and R2; where R3 earns; how much cash its resting orders need."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from r3b import *
from frozen import rules,net
pd.set_option('display.width',230)
for which in('design','late'):
    t=cached(which);o=rules(t);print('=====',which)
    for k in('M strict','M touch','R2 slow, strict','R2 slow, touch'):
        v=o[k].assign(n=net(k,o[k])); c=v.groupby(['ticker','yes'],observed=True).agg(q=('q','mean'),q1=('q','first'),win=('win','first'),event=('event','first'),day=('day','first'),nb=('q','size'),cat=('cat','first'),stake=('stake','sum'),n=('n','sum')).reset_index()
        e=c.groupby('event',observed=True).agg(exp=('q1','sum'),got=('win','sum'),n=('n','sum'),stake=('stake','sum'),cat=('cat','first')); 
        m,s,_=cl(c.q1-100*c.win,np.ones(len(c)),c.day)
        print(k,'contracts',len(c),'events',len(e),'days',c.day.nunique(),'| long shots that won',int(c.win.sum()),'expected at price %.1f'%(c.q1.sum()/100),'| one bet a contract: %.2f cents (%.2f)'%(m,s),'| stake share of top 5 events %.2f'%(e.stake.nlargest(5).sum()/e.stake.sum()))
        print('   by category',c.groupby('cat',observed=True).apply(lambda x:f"{len(x)}: won {int(x.win.sum())} exp {x.q1.sum()/100:.0f}").to_dict())
    f=frozenR3(t);f['n']=f.g-mfee(f.q,f.ts); f['w']=np.minimum(f['size'],100);f['usd']=f.n*f.w/100
    print('R3 by category\n',f.groupby(f['cat'].astype(str)).agg(fills=('n','size'),events=('event','nunique'),net=('n','mean'),usd100=('usd','sum')).round(2).to_string())
    u=f.groupby(f.series.astype(str)).usd.sum().sort_values(ascending=False);print('top series',u.head(8).round(0).to_dict(),'share of top 1%% fills in profit %.2f'%(f.usd.nlargest(len(f)//100).sum()/f.usd.sum()))
    fee=np.ceil(np.floor(f.w)*1.75*.02*.98-1e-9)/100*(f.ts>=MK0); k=np.floor(f.w); print('whole contracts, fee rounded up a fill: $%.0f, fills %d'%((k*f.g/100-fee).sum(),(k>=1).sum()))
    mo=f.groupby(f.close.dt.strftime('%Y-%m')).agg(fills=('n','size'),net=('n','mean'),usd=('usd','sum')).round(2);print(mo.tail(14).to_string())
    x=t[~t['cat'].isin(['Financials','Crypto'])];l=x.groupby('ticker',observed=True).agg(a=('ts','min'),b=('close','first'));days=pd.date_range(l.a.min().floor('D'),l.b.max(),freq='D');live=[((l.a<=d)&(l.b>d)).sum() for d in days[::7]];print('live contracts outside Financials and Crypto: median %.0f, largest %.0f; cash behind two bids of 100 contracts: median $%.0f'%(np.median(live),max(live),np.median(live)*4))
