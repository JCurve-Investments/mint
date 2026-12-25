"""Kraken against Binance fill by fill: depth and rebound against each venue's own reference; fills of one venue looked up on the other. Descriptive."""
from runk import *
have=[d for d in J['order'] if os.path.exists(D+f't/{d}.parquet')];F=pd.read_parquet(D+'fills.parquet');FB=pd.read_parquet(D+'fills_bin.parquet');R=[];RB=[];HS=(1,5,15)
FB=FB[FB.date.dt.strftime('%Y-%m-%d').isin(have)]
def back(L,i,t,g):
    """minutes until a close at or above g, 241 if not within four hours"""
    z=np.flatnonzero(L[i,t+1:t+241]>=g);return int(z[0])+1 if len(z) else 241
def at(tp,i,t): return float(tp.L[i,min(t,tp.T-1)])
for ch in chains(have):
    m,K,b0,T,X,g,hv=load(ch);dn,src,ob=screen(m,K,b0,T);ib=[i for i,k in enumerate(K) if NM[k]=='XBT/USD'];tp=Trades(X,T,b0,X[ib[0]][0],True,hv,ob);lk=np.full((len(K),T),np.nan)
    for i,(t,p,q,a) in enumerate(X):
        if len(t): s=pd.Series(p).groupby((t//60).astype(int)).min();lk[i,s.index]=s.values
    lb=ob.Z[:,:,2].astype('f8')
    for r in F[(F.chain==ch[0])&(F.form.isin(['C','R1']))].itertuples():
        i,t=r.i,r.m
        if not src[i]: continue
        j=((t-1)//5)*5-1;rb=ob.L[i,j];d=dict(form=r.form,leg=r.leg,ws=r.ws,t=r.t,kfall=np.nanmin(lk[i,t:t+5])/r.ref-1,bfall=np.nanmin(lb[i,t:t+5])/rb-1,bnow=np.nanmin(lb[i,t-1:t+2])/rb-1,klow=r.low,gap=r.ref/rb-1)
        for h in HS: d[f'k{h}']=at(tp,i,t+h)/r.ref-1;d[f'b{h}']=at(ob,i,t+h)/rb-1
        P=1-(.08 if not(r.form=='C' and r.leg==1) else .16);d.update(khalf=back(tp.L,i,t,r.ref*(1+P)/2),bhalf=back(ob.L,i,t,rb*(1+P)/2),kfull=back(tp.L,i,t,r.ref),bfull=back(ob.L,i,t,rb));R.append(d)
    lo,hi=b0+200,b0+T-600
    for r in FB[(FB.t>=lo)&(FB.t<hi)&(FB.form.isin(['C','R1']))].itertuples():
        i=r.i;t=int(r.t-b0);j=((t-1)//5)*5-1;q=F[(F.form==r.form)&(F.leg==r.leg)&(F.ws==NM[r.k])&((F.t-r.t).abs()<=5)];RB.append(dict(form=r.form,leg=r.leg,ws=NM[r.k],raw=r.raw,both=len(q)>0,fetched=bool(hv[i,t]),kfall=(np.nanmin(lk[i,t:t+5])/tp.L[i,j]-1) if np.isfinite(lk[i,t:t+5]).any() else np.nan,bfall=np.nanmin(lb[i,t:t+5])/r.ref-1,kraw=float(q.raw.iloc[0]) if len(q) else np.nan))
r=pd.DataFrame(R);b=pd.DataFrame(RB);r.to_parquet(D+'cmp_k.parquet');b.to_parquet(D+'cmp_b.parquet');O={}
for f in('C','R1'):
    z=r[r.form==f];y=b[b.form==f];c=(z.t//1440);o=dict(fills_on_binance_coins=len(z),deeper=float((z.kfall<z.bfall).mean()))
    def se(v): g=v.groupby(c.loc[v.index]).sum();return float(((v-v.mean()).groupby(c.loc[v.index]).sum()**2).sum()**.5/len(v))
    for n in ('kfall','bfall'): o[n]=100*float(z[n].median())
    dif=100*(z.kfall-z.bfall);o['fall_diff']=[float(dif.mean()),se(dif),float(dif.median())];o['level by minute, % of the reference']={h:[round(100*float(z[f'k{h}'].mean()),2),round(100*float(z[f'b{h}'].mean()),2),round(100*se(z[f'k{h}']-z[f'b{h}']),2)] for h in HS}
    o['minutes to regain half of the way from the order to the reference (median Kraken, Binance; share Kraken sooner, later)']=[float(z.khalf.median()),float(z.bhalf.median()),float((z.khalf<z.bhalf).mean()),float((z.khalf>z.bhalf).mean())];o['full within 4 h']=[float((z.kfull<241).mean()),float((z.bfull<241).mean()),float((z.kfull<z.bfull).mean()),float((z.kfull>z.bfull).mean())]
    k=z.kfall.abs();o['share of the fall regained']={h:[round(float(((z[f'k{h}']-z.kfall)/k).median()),2),round(float(((z[f'b{h}']-z.bfall)/z.bfall.abs()).median()),2)] for h in HS}
    o['binance not at the order (under 1/1000 above)']=float((z.bfall>-(.08 if f=='R1' else .08)).mean());o['binance fills']=len(y);o['also on kraken']=float(y.both.mean());o['pair fetched']=float(y.fetched.mean());o['raw both: binance, kraken']=[100*float(y[y.both].raw.mean()),100*float(y[y.both].kraw.mean())];o['raw binance only']=100*float(y[~y.both].raw.mean());O[f]=o;print(f,json.dumps(o,indent=0).replace('\n',' '))
json.dump(O,open('../out/compare.json','w'),indent=1)
