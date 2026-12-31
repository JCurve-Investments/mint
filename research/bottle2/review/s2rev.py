"""holder form at real fills. import and call"""
import numpy as np,pandas as pd,sys
from gap import *
E=pd.read_csv('../base_gold.csv',index_col=0,parse_dates=True)
def load(ex): 
    O=pd.read_parquet(f'/tmp/bk/review/gap_{ex}.parquet'); O['held']=E.held.reindex(O.index); return O
def signal(O,mid=60,look='16',price='p'): # p last trade, mid = middle of last buy and sell
    P=O[price+look]*O['u'+look]; g=O.G if look!='10' else O.Go; x=np.log(P/g); return x-x.rolling(mid,min_periods=min(30,mid)).median()
def run(O,x,th=.005,size=1,fee=.001,fund=.0002,T=20,lag=0,x10=None,hh='17',weights=True,fundlag=0,force=None):
    """state decided at 16:00 of day i+lag's yesterday; token at 17:00. x10: a second look at 10:00 with fills at 10:00"""
    n=len(O); T17=(O['mid17']*O.u17).values; G=O.gld.values; h=np.nan_to_num(O.held.values) if weights else np.ones(n); xs=x.shift(lag).values
    B=(O[f'b17_{size}']*O.u17).values; S=(O[f's17_{size}']*O.u17).values
    gain=np.zeros(n); st=np.zeros(n); tr=[]; s=0; t=0; miss=0; eT=eG=0
    if x10 is not None: y=x10.values; T10=(O.mid10*O.u10).values; B10=(O[f'b10_{size}']*O.u10).values; S10=(O[f's10_{size}']*O.u10).values; Go=O.gldo.values
    for i in range(n):
        # day's move since yesterday's 17:00 / close
        if s and i: gain[i]+=w*(np.log(T17[i]/mT)-np.log(G[i]/mG)) if x10 is None else 0
        if x10 is not None:
            # 10:00 look
            if s and i:
                if y[i]>=0 and S10[i]==S10[i]: g=w*(np.log(S10[i]/mT)-np.log(Go[i]/mG)-fee-fund); gain[i]+=g; tr[-1]['g']+=g; tr[-1]['out']=i; s=0
                else: g=w*(np.log(T17[i]/mT)-np.log(G[i]/mG)); gain[i]+=g; tr[-1]['g']+=g
            elif not s and i and h[i-1]>0 and y[i]<-th and B10[i]==B10[i]:
                w=h[i-1]; s=1; t=i; g=w*(np.log(T17[i]/B10[i])-np.log(G[i]/Go[i])-fee-fund); gain[i]+=g; tr.append(dict(i=i,g=g,w=w,x=y[i],look='open',out=i))
        elif s and i: tr[-1]['g']+=gain[i]
        if s and (xs[i]>=0 or i-t>=T or h[i]==0):
            if S[i]==S[i]: g=w*(np.log(S[i]/T17[i])-fee-fund); gain[i]+=g; tr[-1]['g']+=g; tr[-1]['out']=i; s=0
            else: miss+=1
        elif not s and h[i]>0 and xs[i]<-th:
            if B[i]==B[i]: w=h[i]; s=1; t=i; g=w*(np.log(T17[i]/B[i])-fee-fund); gain[i]+=g; tr.append(dict(i=i,g=g,w=w,x=xs[i],look='close',out=i))
            else: miss+=1
        if s and h[i]>0 and h[i]!=w and i>t: gain[i]-=abs(h[i]-w)*(fee+fund+.0005); w=h[i]
        mT,mG=T17[i],G[i]; st[i]=s*(w if s else 0)
    r=pd.Series(gain,O.index); r=r[r.index>='2020-10-12']; tr=pd.DataFrame(tr); return r,pd.Series(st,O.index)[r.index],tr,miss
def summ(r): m=r.groupby(r.index.to_period('M')).sum(); return 25200*r.mean(),25200*m.std()*len(m)**.5/len(r)
def show(n,o):
    r,s,tr,miss=o; a,b=summ(r); e,f=summ(r[:'2022']); g,h=summ(r['2023':]); print(f"{n:34s} {a:+.2f} ({b:.2f}) | to 2022 {e:+.2f} ({f:.2f}), 2023 on {g:+.2f} ({h:.2f}) | trades {len(tr)}, won {100*(tr.g>0).mean():.0f}%, mean {100*(tr.g/tr.w).mean():.2f}%, worst {100*(tr.g/tr.w).min():.2f}%, days in token {100*(s>0).mean():.0f}%, missed {miss}")
if __name__=='__main__':
    ex=sys.argv[1]; fee=float(sys.argv[2]) if len(sys.argv)>2 else .001; O=load(ex); x=signal(O); xm=signal(O,price='mid')
    print(ex,'fee',fee,'gap mean %.2f%%, swing %.2f%%; from middle swing %.2f%%, shares under -.5%%: %.2f over +.5%%: %.2f'%(100*np.log(O.p16*O.u16/O.G).mean(),100*np.log(O.p16*O.u16/O.G).std(),100*x.std(),(x<-.005).mean(),(x>.005).mean()))
    ok=O.held.fillna(0)>0; print('E1 holds gold on %.0f%% of days, average weight %.2f; when held, gap under -.5%% on %.0f%%'%(100*ok.mean(),O.held.mean(),100*(x[ok]<-.005).mean()))
    print('unit gold half, points a year'); M=run(O,x,fee=fee); show('MAIN $1k',M)
    for X in(5,25): show(f'${X}k',run(O,x,size=X,fee=fee))
    r=M[0]; print('by year',{k:round(100*v,2) for k,v in r.groupby(r.index.year).sum().items()},'half-years won',(r.groupby([r.index.year,r.index.month>6]).sum()>0).mean())
    m=r.groupby(r.index.to_period('M')).sum(); print('half (whole MINT) %.2f (%.2f); best 3 months share %.0f%%; best 5 trades share %.0f%%; without them %.2f'%(summ(r)[0]/2,summ(r)[1]/2,100*m.nlargest(3).sum()/m.sum(),100*M[2].g.nlargest(5).sum()/M[2].g.sum(),(M[2].g.sum()-M[2].g.nlargest(5).sum())/len(r)*25200))
    show('signal from mid quotes',run(O,xm,fee=fee)); 
    show('always holding gold (weight 1)',run(O,x,fee=fee,weights=False))
    for th in(.003,.008,.012): show(f'threshold {100*th:.1f}%',run(O,x,th,fee=fee))
    for k in(30,90): show(f'middle {k} days',run(O,signal(O,k),fee=fee))
    x0=np.log(O.p16*O.u16/O.G); show('against zero, no middle',run(O,x0,fee=fee))
    show('one day late',run(O,x,lag=1,fee=fee)); show('double fee',run(O,x,fee=2*fee)); 
    for f in(.0025,.004): show(f'fee {100*f:.2f}%',run(O,x,fee=f))
    z=[summ(run(O,pd.Series(np.roll(x.values,k),x.index),fee=fee)[0])[0] for k in range(60,1160,25)]; print('shifted copies mean %.2f swing %.2f best %.2f'%(np.nanmean(z),np.nanstd(z),np.nanmax(z)))
    x10=np.log(O.p10*O.u10/O.Go)-np.log(O.p16*O.u16/O.G).rolling(60,min_periods=30).median().shift(1); show('two looks, open and close',run(O,x,x10=x10,fee=fee)); show('two looks, .8%',run(O,x,.008,x10=x10,fee=fee)); show('two looks $5k',run(O,x,size=5,x10=x10,fee=fee)); show('two looks fee .40%',run(O,x,x10=x10,fee=.004)); show('two looks, .8% fee .40%',run(O,x,.008,x10=x10,fee=.004))
    print('break-even fee one way: %.2f%%'%(100*(fee+r.sum()/(2*M[2].w.sum()))))
    # total loss: gain a year against share of capital sitting in the token
    a=summ(r)[0]/100; s=M[1].mean(); print('average weight in token over all days %.3f of the gold half; break-even yearly chance of losing it all %.1f%%; at lower error edge (minus 2) %.1f%%'%(s,100*a/s,100*(a-2*summ(r)[1]/100)/s))
