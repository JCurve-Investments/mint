from lib import *
M=real(); c={}; I=targets(M,XR,'E1',c); r,L,S,H,O=ex(M,I); h=pd.DataFrame(H,columns=HRC); day=np.repeat(np.arange(len(RD)),24); ir=M.ir; pd.set_option('display.width',250)
pl=pd.DataFrame(dict(coins_exchange=h.cx,coins_keepers=h.ck,exch_dollars_plus=h.D.clip(lower=0),exch_owed=h.D.clip(upper=0),gold_fund=h.G,crash_dollars=h.K,tbills=h['T'].clip(lower=0),broker_owed=h['T'].clip(upper=0))); assert np.allclose(pl.sum(1),1)
pl['short']=h.q.clip(upper=0); pl['long_contract']=h.q.clip(lower=0); pl['net_bitcoin']=h.cx+h.ck+h.q; pl['at_exchanges']=h.cx+h.K+h.D; pl['working_net_bitcoin_plus_gold']=pl.net_bitcoin+h.G; pl['gross_all']=h.cx+h.ck+h.q.abs()+h.G+h.K; pl['money_placed_outside_tbills']=h.cx+h.ck+h.G+h.K+h.D.clip(lower=0)
out=[]
for a in WINS:
    on=won(a)[day]; q=100*pl[on]; t=pd.DataFrame(dict(mean=q.mean(),low=q.min(),p5=q.quantile(.05),p95=q.quantile(.95),peak=q.max(),peak_day=[str(RD[day[i]].date()) for i in q.abs().idxmax()])); print(a); print(t.round(1).to_string()); out.append(t.assign(start=a[:4]))
    y=100*365*pd.DataFrame(S,columns=SRC)[won(a)]; m=y.mean(); ix=eng.cb(len(y),1000,seed=7); er=y.values[ix].mean(1).std(0); print(pd.DataFrame(dict(points=m,err=er)).round(2).T.to_string()); btc=m.coins+m.short; print('net Bitcoin price',round(btc,2),'gold',round(m.gold,2),'arithmetic sum',round(m.sum(),2),'compound return',round(float(cagr(r[won(a)])),2))
    N=won(a); 
    for k,v in dict(gold=S[N,5],crash=S[N,6],coins_short=S[N,0]+S[N,1]).items(): print('  ',k,'share of sum %',round(100*v.mean()/S[N].sum(1).mean(),1))
    print('T-bill rate used %',round(36500*ir[N].mean(),2),'crash book income on its dollars % a year',round(36500*M.kd[N].mean(),2),'days with crash loss',(M.kd[N]<0).sum(),'worst',round(100*M.kd[N].min(),1))
    print('idle at the exchange above zero: mean %',round(q.exch_dollars_plus.mean(),2),'lost interest a year',round(100*365*(pl.exch_dollars_plus.values[on]*ir[day][on]).mean(),3),'crash dollars lost interest',round(100*365*(h.K.values[on]*ir[day][on]).mean(),3),'interest owed extra',round(m.owed,3))
pd.concat(out).to_csv('out_places.csv',float_format='%.2f')
# yearly sources
y=pd.DataFrame(100*S,columns=SRC,index=RD); y['net_btc']=y.coins+y.short; print(y.groupby(y.index.year)[['net_btc','gold','funding','tbill','crash','owed','cfee','cslip','cswap','cgold','cfundfee','cgoldfee']].sum().round(2).to_string()); y.groupby(y.index.year).sum().to_csv('out_sources_year.csv',float_format='%.3f')
Dd=pd.DataFrame(S,columns=SRC,index=RD).add_prefix('pnl_'); Dd['ret']=r; pl.groupby(day).mean().set_index(RD).join(Dd).to_csv('daily_ledger.csv',float_format='%.6f')
# counted twice
on=won(WINS[0])[day]; T=h['T'].values
print('hours T-bill cash under zero',(T[on]<0).sum(),'least %',round(100*T[on].min(),2),'day',RD[day[on][T[on].argmin()]].date())
free=h['T']+np.minimum(h.D,0); print('free cash after what is owed at the exchange: least',round(100*free[on].min(),2),'hours under 0',(free[on]<0).sum(),'days',len(set(day[on][free[on]<0])))
both=(np.minimum(h.D,0)<-.05)&(h.K>0); print('hours exchange owed over 5% while crash dollars stand',both[on].sum()); need=(-(free)).clip(lower=0).clip(upper=h.K); dbl=on&(need>0); print('crash dollars also needed for the refill: hours',dbl.sum(),'mean % when so',round(100*need[dbl].mean(),2),'max',round(100*need[dbl].max(),2))
gap=.10-h.K; print('crash tenth short by over 1 point: share of hours %',round(100*(gap[on]>.01).mean(),2),'mean crash %',round(100*h.K[on].mean(),2), 'days',len(set(day[on&(gap.values>.01)])))
kk=np.argsort(M.kd+(~won(WINS[0]))*9)[:20]; km=np.argsort(M.km+(~won(WINS[0]))*9)[:20]
rows=[]
for d in sorted(set(kk[:12])|set(km[:12])|set(np.argsort(r+(~won(WINS[0]))*9)[:12])): s=slice(24*d,24*d+24); x=h[s]; rows.append((RD[d].date(),100*r[d],100*M.kd[d],100*M.km[d],100*x.K.mean(),100*x['T'].min(),100*x.D.min(),100*x.D.max(),x.cover.min(),x.mult.min(),100*(x['T']+np.minimum(x.D,0)).min(),100*(x.cx+x.ck+x.q).mean()))
print(pd.DataFrame(rows,columns='day ret crash_ret crash_low K T_min D_min D_max cover_min mult free_min net_btc'.split()).round(2).to_string(index=False))
# safety
for a in WINS:
    on=won(a)[day]; x=h[on]; print(a,'least cover of the short',round(x.cover.min(),3),RD[day[x.cover.idxmin()]].date(),'price multiple that closes',round(x.mult.min(),2),RD[day[x.mult.idxmin()]].date(),'1% of hours',round(x.mult.quantile(.01),2),'largest short %',round(100*-x.q.min(),1))
rh=M.H/M.p[:-1]-1; o24=won(WINS[0])[day]; print('largest rise in an hour %',round(100*rh[o24].max(),1)); mx=pd.Series(M.H).rolling(24).max().shift(-23).values/M.p[:-1]; print('largest rise in 24 h %',round(100*np.nanmax(mx[o24])-100,1)); m3=pd.Series(M.H).rolling(72).max().shift(-71).values/M.p[:-1]; print('72 h',round(100*np.nanmax(m3[o24])-100,1))
