"""After the result, not registered: gaps in trade numbers, independent look at each fill, without the best episodes, ratio to Binance with its error, since 2022, same days on three venues."""
from ana import *
from runk import load,chains
K=pd.read_parquet(D+'fills.parquet');B=pd.read_parquet(D+'fills_bin.parquet');CB=pd.read_parquet(D+'fills_cb.parquet');W_=pd.read_parquet(D+'fills_own.parquet');O={}
# 1 Bitcoin gaps: were trade numbers left out?
for r in json.load(open('../out/dead.json')):
    if r['dead']:
        x=pd.read_parquet(D+f"t/{r['day']}.parquet");x=x[x.k.astype(str)=='XXBTZUSD'].sort_values('id');a,b=min(r['mins'])*60,max(r['mins'])*60+60;p=x[x.t<a].tail(1);q=x[x.t>=b].head(1)
        for m in r['mins']: pass
        print('gap',r['day'],pd.to_datetime([p.t.iloc[0],q.t.iloc[0]],unit='s'),'numbers',int(p.id.iloc[0]),int(q.id.iloc[0]),'rows between',int(((x.t>=a)&(x.t<b)).sum()))
T=[]
for d in days:
    x=pd.read_parquet(D+f't/{d}.parquet');x=x[x.k.astype(str)=='XXBTZUSD'];g=np.array(J['gate'][d]);t=np.sort(x.t.values);
    if len(t)<2: continue
    w=np.diff(t);u=np.flatnonzero(w>30);T+=[(d,round(float(w[k])),int((t[k]//60))) for k in u if ((t[k]//60)in g)and((t[k+1]//60)in g) and t[k+1]-t[k]<1800]
print('longest silences in Bitcoin inside gate minutes, seconds',sorted(T,key=lambda z:-z[1])[:8]);O['silences']=[z[:2] for z in sorted(T,key=lambda z:-z[1])[:8]]
# 2 each C fill again straight from the file
bad=0;n=0
for d,z in K[K.form.isin(['C','R1'])].groupby(K.chain):
    pass
for ch in chains(days):
    x=pd.concat([pd.read_parquet(D+f't/{d}.parquet').astype({'k':str}) for d in ch]).drop_duplicates(['k','id','t','p','q'])
    for r in K[(K.chain==ch[0])&(K.form.isin(['C','R1']))].itertuples():
        y=x[x.k==r.k].sort_values(['t','id']);m=r.t;end=((m-1)//5)*5*60;ref=y[y.t<end].p.iloc[-1];n+=1;f=y[(y.t>=m*60)&(y.t<(m+1)*60)];sale=y[(abs(y.t-(r.b0*60+r.tx))<1e-3)]
        ok=abs(ref/r.ref-1)<1e-9 and f.p.min()<r.P and abs(r.P/(ref*(1-r.depth))-1)<1e-9 and (abs(sale.p-r.px)<1e-9).any();bad+=not ok
print('fills looked up again',n,'wrong',bad);O['recheck']=[n,bad]
# 3 without the best
from stat3 import epi
for f in('C','R1'):
    k=K[K.form==f];v=100*k.w*(k.raw-.012);d=pd.to_datetime(sorted(days));g=pd.Series(np.cumsum(np.r_[True,np.diff(d)>=np.timedelta64(3,'D')]),index=d);e=v.groupby(k.date.map(lambda q:g[g.index<=q].iloc[-1])).sum().reindex(g.unique(),fill_value=0.);s=np.sort(e.values)[::-1];print(f,'episodes',[round(float(a),2) for a in s])
    for q in(1,2,3): w=s[q:];print('  without the best',q,round(w.sum(),2),'t',round(w.mean()/w.std(ddof=1)*len(w)**.5,2))
    # 4 ratio to Binance same coins and days, jackknife over episodes
    b=B[B.form==f];bs=on(b);h=100*(bs.w*(bs.raw-.012));eb=h.groupby(bs.date.map(lambda q:g[g.index<=q].iloc[-1])).sum().reindex(g.unique(),fill_value=0.).values;ek=e.values;N=len(ek);R=ek.sum()/eb.sum();jk=np.array([(ek.sum()-ek[i])/(eb.sum()-eb[i]) for i in range(N)]);se=((N-1)/N*((jk-jk.mean())**2).sum())**.5
    al=epi(b,b.w*(b.raw-.012),sorted(set(b.date.dt.strftime('%Y-%m-%d'))),1000);pt=R*al['sum']/YR;ps=pt*((se/R)**2+(al['se']/al['sum'])**2)**.5;l=b[b.date>='2022'];l1=100*(l.w*(l.raw-.012)).sum()/3.5;print(f,'Kraken / Binance same days',round(R,3),round(se,3),'Binance all days same coins at 1.20',round(al['sum']/YR,2),round(al['se']/YR,2),'-> Kraken points',round(pt,2),round(ps,2),'since 2022',round(R*l1,2));O[f]=dict(ratio=R,ratio_se=se,points=pt,points_se=ps,since2022=R*l1)
    k2=K[(K.form==f)&(K.date>='2022')];b2=bs[bs.date>='2022'];print('   finished days since 2022: Kraken',round(100*(k2.w*(k2.raw-.012)).sum(),2),'Binance',round(100*(b2.w*(b2.raw-.012)).sum(),2))
    c=on(CB[CB.form==f]);z=on(W_[(W_.form==f)&(W_.set=='b')]);print('   same 32 days, before costs a fill: Kraken',round(100*k.raw.mean(),2),len(k),'Coinbase',round(100*c.raw.mean(),2),len(c),'Binance 1-100',round(100*z.raw.mean(),2),len(z))
    print('   worst single fill',round(100*k.raw.min(),1),k.ws[k.raw.idxmin()],'lowest mark',round(100*k.low.min(),1))
json.dump(O,open('../out/after.json','w'),indent=1,default=float)
