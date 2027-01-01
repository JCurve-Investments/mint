"""M5: weekend change of the price of time, faded. Clock UTC. b = ln(dated/perp), contract nearest 90 days."""
from m2 import *
def H(k,coins,h0):
    f=pd.read_parquet(P+k+'.parquet'); f=f[(f.t%86400).isin([20*3600,21*3600])&f.s.str.split('USD').str[0].isin(coins)]; f['d']=pd.to_datetime(f.t,unit='s'); return f.pivot_table(index='d',columns='s',values='o'),f.pivot_table(index='d',columns='s',values='v')
def ev(k,coins,start=4,span=2,thr=.001):   # start weekday Friday=4; signal start+span 20:00, in 21:00, out next day 20:00
    p,v=H(k,coins,0); q=np.log(p); o=[]; D=pd.date_range(p.index[0].normalize(),'2025-06-29')
    for c in coins:
        perp=c+('USDT' if k=='um' else 'USD_PERP'); S=[s for s in p if s.startswith(c+('USDT_' if k=='um' else 'USD_')) and s[-6:].isdigit()]; B=q[S].sub(q[perp],axis=0).to_dict('index'); ex={s:pd.to_datetime('20'+s[-6:]) for s in S}
        for d in D[D.weekday==start]:
            h=pd.Timedelta(hours=20); a=d+h; b=a+pd.Timedelta(days=span); n=b+pd.Timedelta(hours=1); e=b+pd.Timedelta(days=1); L=[s for s in S if (ex[s]-d).days>=10]
            if not L or any(t not in B for t in(a,b,n,e)): continue
            s=min(L,key=lambda s:abs((ex[s]-d).days-90)); z=[B[t][s] for t in(a,b,n,e)]
            if any(x!=x for x in z): continue
            w=z[1]-z[0]; o.append((b,c,w,-np.sign(w)*(z[3]-z[2]) if abs(w)>thr else np.nan,-np.sign(w)*(z[2]-z[1])))
    return pd.DataFrame(o,columns='t c w gain hour'.split())
def sh(x,nm):
    y=x.dropna(subset=['gain']); g=y.groupby('t').gain.mean()*100; r=np.corrcoef(x.w,0*x.w+1)[0,1] if 0 else 0; print(f'{nm}: weekends {len(x)}, trades {len(y)}, mean |change| {100*x.w.abs().mean():.3f}%, given back gross {g.mean():+.3f}% ({g.std()/len(g)**.5:.3f}), net taker {g.mean()-.2:+.3f}, resting {g.mean()-.08:+.3f}, by year',(y.gain*100).groupby(y.t.dt.year).mean().round(3).to_dict())
if __name__=='__main__':
    import sys; C='ADA BCH BNB DOT LINK LTC XRP SOL'.split(); x=ev('um',['BTC','ETH']); m=ev('um',['BTC','ETH'],1)
    sh(x[x.t<'2023'],'DEV weekend BTC ETH'); sh(m[m.t<'2023'],'DEV control Tue-Thu')
    if len(sys.argv)>1: sh(x[x.t>='2023'],'EXAM weekend BTC ETH'); sh(m[m.t>='2023'],'EXAM control'); sh(ev('cm',C),'FRESH eight coins'); sh(ev('cm',C,1),'FRESH control')
