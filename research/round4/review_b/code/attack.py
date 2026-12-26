import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/mint/research/round4/review_b/code')
from launch import *
mk=pd.read_parquet(R+'mk.parquet'); B=pd.read_parquet(R+'ev.parquet'); B=B[B.p.notna()].reset_index(drop=True); n=B.d0>='2023'; out={}
lv=d.groupby('s').t.max(); B['stopped']=B.s.map(lv)<pd.Timestamp('2025-06-25'); print('delisted by June 2025',sh(cl(B.alt[B.stopped],B.m)),sh(cl(B.btc[B.stopped],B.m)),'still there',sh(cl(B.alt[~B.stopped],B.m)))
ren=['RENDERUSDT','POLUSDT','SUSDT','KAIAUSDT','AUSDT','LUNA2USDT','1000LUNCUSDT','BEAMXUSDT','SKYUSDT','GUSDT','DODOXUSDT','RAYSOLUSDT','RONINUSDT','1000XECUSDT','NEIROETHUSDT','1000BTTCUSDT','VANAUSDT','COOKIEUSDT']; k=B.s.isin(ren[:12]+['1000BTTCUSDT']); print('renames/relaunches in the sample',int(k.sum()),B.s[k].tolist(),'without them since23',sh(cl(B.btc[n&~k],B.m)),'alt all',sh(cl(B.alt[~k],B.m)))
# hourly entry
H={s:g.set_index('t') for s,g in h.groupby('s')}; MK={s:g.set_index('t') for s,g in mk.groupby('s')}
res={q:[] for q in ('1h','6h','24h','worst')}; liq={L:[] for L in (1,2,3)}; hi=[]; cost=[]
for r in B.itertuples():
    g=H[r.s]; T=r.i+DAY; p0=C[r.s][r.i]; p1=C[r.s][r.x]
    for q,k in (('1h',1),('6h',6),('24h',24)): x=g.o.get(T+pd.Timedelta(hours=k),np.nan); res[q].append((p0-0)/1*0+ (1-p1/x)-(1-p1/p0))
    x=g.l.get(T,np.nan); res['worst'].append((1-p1/x)-(1-p1/p0))
    m=MK.get(r.s); z=(m if m is not None else g); z=z[(z.index>=T)&(z.index<r.x+DAY)]; z=z if len(z)>100 else g[(g.index>=T)&(g.index<r.x+DAY)]; hi.append(z.h.max()/p0-1)
B['hi']=hi
for q in res: a=B.btc+np.array(res[q]); print('entry',q,sh(cl(a[n],B.m)),'alt all',sh(cl(B.alt+np.array(res[q]),B.m)))
print('highest mark price above entry: share of contracts over 33%, 50%, 100%, 200%',[(round((B.hi[n]>u).mean(),3),round((B.hi>u).mean(),3)) for u in (.33,.5,1,2)],'max',B.hi.max())
for L in (1,2,3):
    lim=1/L-.05*(1+1/L); w=B.hi>lim; a=B.btc.where(~w, -1/L-0.004); print(f'{L}x isolated margin: closed by force',round(w[n].mean(),3),'since23',sh(cl(a[n],B.m)),'alt',sh(cl((B.alt.where(~w,-1/L-.006)),B.m)),'worst %.0f%%'%(100*a.min()))
a=B.btc.where(~(B.hi>1),-1.10+B.hb+B.fb); print('order at twice entry, 5% worse',sh(cl(a[n],B.m)),'alt',sh(cl(B.alt.where(~(B.hi>1),-1.10+B.hk+B.fk),B.m)),'worst',a.min())
# expected beta: from earlier events only
P=[]
def path(r): i,x=r.i,r.x; w=(C[r.s][i:x].ffill()/C[r.s][i]); pn=-(w.diff().iloc[1:])+ (F[r.s][i:x]*w.shift()).iloc[1:]; return pn
paths=[path(r) for r in B.itertuples()]
D=pd.date_range('2020-02-01','2025-06-30'); raw=pd.DataFrame(0.,D,['pnl','n','hbtc','halt','cost'])
for r,p in zip(B.itertuples(),paths):
    ix=p.index; raw.loc[ix,'pnl']+=p.values; raw.loc[ix,'n']+=1
    for c,rr,ff in (('hbtc',RB,FB),('halt',BK,BF)): w=(1+rr[ix].fillna(0)).cumprod(); raw.loc[ix,c]+=(w.diff().fillna(w.iloc[0]-1)-ff[ix]*w.shift().fillna(1)).values
    raw.loc[ix[0],'cost']+=.002; raw.loc[ix[-1],'cost']+=.002
raw['btc']=raw.pnl+raw.hbtc-raw.cost; raw['alt']=raw.pnl+raw.halt-raw.cost*1.5; raw.to_parquet(R+'cal.parquet')
def ser(x): b=x.groupby((x.index-x.index[0]).days//91).sum(); N=len(b); return b.std()*np.sqrt(N)
for k in ('btc','alt'):
    for a0 in ('2020-02-01','2023-01-01'):
        x=raw[k][a0:]; yrs=len(x)/365.25; ev=(B.d0>=a0).sum(); print('calendar book',k,a0,'points a year at .25%% stake %.2f (%.2f by 91-day blocks)'%(.25*x.sum()/yrs,.25*ser(x)/yrs),'per contract %.1f (%.1f)'%(100*x.sum()/ev,100*ser(x)/ev),'events/yr %.0f'%(ev/yrs))
print('open at once mean/median/max since 2023',raw.n['2023':].mean(),raw.n['2023':].median(),raw.n['2023':].max(),'date',raw.n.idxmax())
z=raw['2023':]; 
print('beta of the short leg (per contract) to old basket and to BTC since 2023:',[np.polyfit(q[z.n>0],(z.pnl/z.n)[z.n>0],1)[0].round(2) for q in (BK['2023':'2025-06-30'],RB['2023':'2025-06-30'])]);
for w in (1,7,30): print('worst',w,'days at .25%% stake: btc-hedged %.2f, alt-hedged %.2f, unhedged %.2f points, on'%tuple(.25*raw[k].rolling(w).sum().min() for k in ('btc','alt','pnl')),raw.btc.rolling(w).sum().idxmin().date())
hh=[]
for w in ('2023','2024','2025'): hh.append((w,round(.25*raw.btc[w].sum(),2),round(.25*raw.alt[w].sum(),2)))
print('points per calendar year at .25%',hh,[(w,round(.25*raw.btc[w].sum(),2),round(.25*raw.alt[w].sum(),2)) for w in ('2020','2021','2022')])
# beta-hedged with expanding estimate
bet=[];ne=(raw.pnl/raw.n.replace(0,np.nan))
for r in B.itertuples():
    q=pd.DataFrame(dict(a=BK.reindex(ne.index),b=ne))[:r.i].replace([np.inf,-np.inf],np.nan).dropna().iloc[-365:]; bet.append(np.clip(-q.a.cov(q.b)/q.a.var(),0,2) if len(q)>90 else 1.)
B['beta']=bet; B['bh']=B.p+B.fr+B.beta*(B.hk+B.fk)-.003-.003*B.beta; print('beta to old coins used: ',np.quantile(bet,[.1,.5,.9]).round(2),'hedged by it since23',sh(cl(B.bh[n],B.m)),'all',sh(cl(B.bh,B.m)))
# monthly concentration
m=B[n].groupby('m').btc.agg(['sum','count']); s=m['sum'].sort_values(); print('months',len(m),'best 3 of the total %.0f%%'%(100*s.iloc[-3:].sum()/s.sum()),'months negative',(s<0).sum(),'mean without best 3 months',100*s.iloc[:-3].sum()/m['count'][s.index[:-3]].sum())
print('equal-weight months since23 btc %.1f (%.1f) alt'%((100*B[n].groupby('m').btc.mean()).mean(),(100*B[n].groupby('m').btc.mean()).sem()),'%.1f (%.1f)'%((100*B[n].groupby('m').alt.mean()).mean(),(100*B[n].groupby('m').alt.mean()).sem()))
# volume
v=[];v1=[]
for r in B.itertuples(): v.append(QV[r.s][r.i]); g=H[r.s]; v1.append(g.qv.get(r.i+DAY,np.nan))
B['qv']=v;B['qv1']=v1; print('dollar volume of day 2 ($m) q10/50/90',(B.qv[n]/1e6).quantile([.1,.5,.9]).round(1).tolist(),'entry hour',(B.qv1[n]/1e6).quantile([.1,.5,.9]).round(2).tolist())
q=B.qv.rank(pct=True); q3=B[n].qv.rank(pct=True); print('by volume thirds since23',[sh(cl(B.btc[n][(q3>a)&(q3<=a+1/3+1e-9)],B.m)) for a in (0,1/3,2/3)])
neg=B.fr<-.03; print('contracts where shorts paid over 3%',int(neg[n].sum()),sh(cl(B.btc[n&neg],B.m)),'others',sh(cl(B.btc[n&~neg],B.m)))
f3=B.i.map(BK.rolling(30).sum()); print('entry after rising basket (30d>0)',sh(cl(B.btc[n&(f3>0)],B.m)),sh(cl(B.alt[n&(f3>0)],B.m)),'falling',sh(cl(B.btc[n&(f3<=0)],B.m)),sh(cl(B.alt[n&(f3<=0)],B.m)))
sp=pd.read_parquet('/tmp/e8/raw/income/coins.parquet'); sc='s' if 's' in sp else sp.columns[0]; s0=sp.groupby(sc)[[c for c in sp.columns if c in('date','t')][0]].min(); s0.index=[x if str(x).endswith('USDT') else str(x)+'USDT' for x in s0.index]; b=B.s.str.replace(r'^(1000000|1000|1M)','',regex=True).map(pd.to_datetime(s0)); ag=(B.d0-b).dt.days
for nm,w in (('spot older than 30 days',ag>30),('spot new (<=30 days)',ag<=30),('not on Binance spot',b.isna())): print(nm,'since23',sh(cl(B.btc[n&w],B.m)),'alt',sh(cl(B.alt[n&w],B.m)),'all alt',sh(cl(B.alt[w],B.m)))
B.to_parquet(R+'ev2.parquet')
