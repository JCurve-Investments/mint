"""seven measurable dimensions of a window of about a quarter; frequencies in real markets; chance of a condition nobody has seen (Good-Turing)"""
import numpy as np,pandas as pd,real,sys
DIM=dict(direction=('down','sideways','up'),volatility=('calm','normal','wild'),path=('swinging back','irregular','persistent'),jumps=('none','jump'),swing_change=('calming','steady','rising'),pace=('turning','slowing or steady','speeding up'),start=('near high','deep below'))
def describe(p,n,long=None):
    """p: daily prices; windows of n days, one after another -> table of levels (0..), window start"""
    r=np.diff(np.log(p)); O=[]; q=len(p)
    for a in range(n*4,len(r)-n+1,n):
        x=r[a:a+n]; s=x.std(); past=r[max(0,a-16*n):a].std()
        if not s>0 or not past>0 or (x==0).mean()>.2: continue
        z=x.sum()/(s*n**.5); m=x-x.mean(); k=5; vr=np.convolve(m,np.ones(k),'valid').var()/(k*m.var())*(n/(n-k+1.))
        h1,h2=x[:n//2],x[n//2:]; u=h2.std()/max(h1.std(),1e-9); m1,m2=h1.sum(),h2.sum(); hi=p[max(0,a-4*n):a+1].max()
        O.append((a,0 if z<-.7 else 2 if z>.7 else 1,0 if s/past<.7 else 2 if s/past>1.4 else 1,0 if vr<.75 else 2 if vr>1.25 else 1,int(np.abs(m).max()/s>4),0 if u<1/1.3 else 2 if u>1.3 else 1,0 if m1*m2<0 else 2 if abs(m2)>abs(m1) else 1,int(np.log(p[a]/hi)<-1.5*past*(2*n)**.5)))
    return pd.DataFrame(O,columns=['a',*DIM])
def cells(T): return T[list(DIM)].astype(str).agg(''.join,axis=1)
def goodturing(c): v=c.value_counts(); n=len(c); return (v==1).sum()/n
if __name__=='__main__':
    B=real.btc(); G=real.gold(); tb=describe(B['p'][::4],91); tg=describe(G['p'],63); y=real.panel(); P=[]
    for m,g in y.groupby('m'):
        c=g.sort_values('date').c.dropna().values; c=c[c>0]
        if len(c)>1000: t=describe(c,63); t['m']=m; t['when']=g.sort_values('date').date.dropna().values[t.a.values]; P.append(t)
    T=pd.concat(P); T.to_parquet('/tmp/in/panel_cond.parquet'); tot=int(np.prod([len(v) for v in DIM.values()])); print('possible cells',tot)
    rng=np.random.default_rng(1)
    for n,t in(('Bitcoin',tb),('gold',tg),('421 markets',T)):
        c=cells(t); print(f'{n}: {len(t)} quarters, {c.nunique()} cells seen, unseen chance {100*goodturing(c):.1f}%')
        for d,l in DIM.items(): f=[(t[d]==i).mean() for i in range(len(l))]; print('  ',d,', '.join(f'{a} {100*b:.0f}%' for a,b in zip(l,f)))
    # chance of unseen by time: cells of the pool before 2015 against after
    old=T[T.when<np.datetime64('2015-01-01')]; new=T[T.when>=np.datetime64('2015-01-01')]; so=set(cells(old)); print('quarters since 2015 in a cell the pool had not shown before 2015: %.2f%%'%(100*(~cells(new).isin(so)).mean()),'cells',len(so),cells(T).nunique())
    for n,t in(('Bitcoin',tb),('gold',tg)):
        c=cells(t); own=[c.iloc[i] in set(c.iloc[:i]) for i in range(len(c)//2,len(c))]; print(n,'second half of its history: share of quarters in a cell its own past had shown',round(100*np.mean(own)),'%, that the pool had shown',round(100*c.isin(set(cells(T))).mean()),'%')
    # how the next quarter follows this one
    for n,t in(('Bitcoin',tb),('gold',tg),('pool',T)):
        for d in('direction','volatility','path'):
            x=t[d].values[:-1]; z=t[d].values[1:]; ok=np.ones(len(x),bool) if n!='pool' else t.m.values[:-1]==t.m.values[1:]; M=pd.crosstab(x[ok],z[ok],normalize='index').round(2); print(n,d,'next quarter by this quarter',M.values.tolist())
    tb.to_csv('out_cond_btc.csv',index=False); tg.to_csv('out_cond_gold.csv',index=False); cells(T).value_counts().to_csv('out_cond_pool.csv')
