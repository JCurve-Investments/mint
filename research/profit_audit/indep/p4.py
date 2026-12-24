from ledger import *
import json as J
px,_=btc_hourly(); d,B=published(px,parts=True); G=gold_book(); S={}
f=funding(); fd=f.groupby(f.index.normalize()).sum(); k=.03/(fd.mean()*365)
irx=rd('IRX').close.reindex(pd.date_range('2014-01-02','2025-06-30')).ffill()/36500
def L(n,mode='monthly',B=B,G=G,**kw):
    T,_,Dd=ledger(kw.pop('px',px),mode,B,G,record=False,**kw); r=Dd.equity.pct_change().fillna(Dd.equity.iloc[0]/1e4-1); xs=(r-irx.reindex(r.index)).mean()/r.std()*365**.5
    S['ledger '+n]=dict(cagr=T['cagr'],sharpe=T['sharpe'],xsharpe=round(xs,3),vol=round(r.std()*1910.5,2),dd=T['dd_daily'],dd6=T['dd_6h'],dd1=T['dd_1h'],end=T['end_equity']); print(n,mode,S['ledger '+n],flush=True)
for m in('daily','monthly','rule'):
    L(m,m); L(m+' 2016',m,start='2016-01-01',end='2025-06-30')
L('gold holding .40%',hold=.004); L('real funding unscaled',real=fd); L('real funding scaled',real=fd*k)
L('no pair (0 funding,0 upkeep)',pairs=False)
for c in(2,3): 
    L(f'cost x{c}',bfee=.0005*c,bslip=.0003*c,imp=.02*c,gfee=.0025*c,gslip=.0007*c)
L('zero cost',bfee=0,bslip=0,imp=0,gfee=0,gslip=0); L('btc fee .1% (spot)',bfee=.001); L('btc fee .1% daily',mode='daily',bfee=.001)
def P(n,x):
    for w in(W1,W2): S[f'pub {n} {w[0][:4]}']=stat(x.loc[w[0]:w[1]].total); print('pub',n,w[0][:4],{a:float(b) for a,b in stat(x.loc[w[0]:w[1]].total).items()},flush=True)
P('base',d); P('lag1h',published(px,lag=1)); P('lag6h',published(px,lag=6))
gl=rd('GLD'); gr=gl.adj.pct_change(); P('GLD ret, GC signal',published(px,gold=gold_book(ret=gr.fillna(0)))); P('GLD both',published(px,gold=gold_book(pc=gl.close))); P('gold lag0',published(px,gold=gold_book(lag=0))); P('gold lag2',published(px,gold=gold_book(lag=2)))
for w in(W1,W2):
    gc=rd('GCF').close
    for n,s in(('GC',gc),('GLD',gl.adj)):
        s=s.loc[:w[1]]; s0=s.loc[:w[0]].iloc[-1]; print(n,w[0],'buy-hold cagr',100*((s.iloc[-1]/s0)**(365/(pd.Timestamp(w[1])-pd.Timestamp(w[0])).days)-1))
    print('avg gold pos',G.pos.loc[w[0]:w[1]].mean(),'avg btc w',d.w.loc[w[0]:w[1]].mean(),'published gold idle interest contribution pts',50*365*G.int.loc[w[0]:w[1]].mean(), 'btc cost',50*365*pd.concat([b.cost.loc[w[0]:w[1]+' 23:59'] for b in B]).sum()/4/len(d.loc[w[0]:w[1]]),'gold cost',50*365*G.cost.loc[w[0]:w[1]].mean())
# synchronous constant-weight series: same weights, no resetting difference, one clock
g6=pd.date_range('2016-01-01','2025-06-30',freq='6h'); p6=px.reindex(g6); W=pd.concat([b.w.reindex(g6).ffill() for b in B],axis=1).mean(axis=1).shift(1)
C=sum(b.cost.reindex(g6).fillna(0) for b in B)/4
s=(W*p6.pct_change()-C); s=s.groupby((g6-pd.Timedelta('1h')).normalize()).sum()
for w in(W1,W2):
    x=s.loc[w[0]:w[1]]; tot=.5*(x+d.carry.loc[w[0]:w[1]]+G.net.loc[w[0]:w[1]]); st=stat(tot); print('synchronous clock',w[0],{a:float(b) for a,b in st.items()},'btc only',stat(x)['sharpe'],'btc vol',x.std()*1910.5,'staggered vol',d.btc.loc[w[0]:w[1]].std()*1910.5); S['sync '+w[0]]=st
    y=tot-irx.reindex(tot.index); print('  excess sharpe',y.mean()/tot.std()*365**.5)
# pair: spot .75H, perp = net-.75H, margin .25H; unit H, hourly
h=pd.date_range('2020-01-01','2025-06-26',freq='h'); p=px.reindex(h).values; w=pd.concat([b.w.reindex(h).ffill() for b in B],axis=1).mean(axis=1).ffill().bfill().values
for every,thr in((24,None),(168,None),(720,None),(0,.10)):
    H=1.;sp=.75/p[0];pu=(w[0]-.75)/p[0];M=.25;cost=0;mr=9;neg=0;cum=0.;nliq=0
    for i in range(1,len(h)):
        M+=pu*(p[i]-p[i-1]); H=M+sp*p[i]; sh=-pu*p[i]
        if sh>.02*H: mr=min(mr,M/sh); nliq+=M/sh<.01
        if h[i].hour%6==0 and w[i]!=w[i-1]: pu=w[i]*H/p[i]-sp     # rule trades already charged in the ledger
        go=(every and i%every==0) or (thr and pu<0 and M/(-pu*p[i])<thr+.0)
        if go:
            n=.75*H/p[i]; c=abs(n-sp)*p[i]*.0021/H; M-=0; cum+=c; M=H-n*p[i]; pu+=sp-n; sp=n
    y=len(h)/8760; print('pair reset every h',every,thr,'cost %/yr of half',round(100*cum/y,3),'min margin/short',round(mr,3),'hours <1%',nliq)
mx=[max((p[i:i+24*7].max()/p[i]-1)*max(.75-w[i],0) for i in range(0,len(p)-1,6))]; print('worst 7d short-leg loss / half with no action',mx)
J.dump(S,open('sensitivities.json','w'),default=float,indent=1)
r_=J.load(open('results.json')); r_['sensitivities']=S; J.dump(r_,open('results.json','w'),default=float,indent=1)
