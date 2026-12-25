"""Rule 2 fixed at K = .5: coins 31 to 60 (unused), Bitcoin, assumed paths, both rules side by side."""
from fund import *; O={}; T=bill(); F=panel2(); assert F.shape[1]==30 and not set(F)&set(panel()); print(list(F)); ix=cb(len(F)); r1=lambda f,t:rule(f,t,14,5); r2=lambda f,t:rule2(f,t,.5); RU={'rule 1 (level)':r1,'rule 2 (sum)':r2}
for nm,r in RU.items():
    for ck,c in COST.items():
        g=pd.DataFrame({s:gain(F[s].dropna(),T,r(F[s].dropna(),T),c) for s in F}); m=g.mean(axis=1).fillna(0).values; m0=(g.mean(axis=1)*0).values; O[f'coins 31-60, {nm}, {ck}']=dict(gain=365*np.nanmean(g.mean(axis=1)),se=float(365*m[cb(len(m))].mean(1).std()),better=100*float((g.mean()>0).mean()),by_year={int(y):float(v) for y,v in g.mean(axis=1).groupby(g.index.year).sum().items()})
        print(nm,ck,{k:(round(v,2) if isinstance(v,float) else {a:round(b,2) for a,b in v.items()}) for k,v in O[f'coins 31-60, {nm}, {ck}'].items()})
f=panel(btc=True)['BTCUSDT'][:'2025-06-26']; ix=cb(len(f)); S=.375
def look(K,c): on=rule2(f,T,K); g=S*gain(f,T,on,c); x=g.values; return on,g,365*x.mean(),float(365*x[ix].mean(1).std())
for c in(.12,.17,.47):
    on,g,m,se=look(.5,c); O[f'Bitcoin, rule 2, {c}']=dict(gain=m,se=se,off=100*float((1-on).mean()),switches=float(on.diff().abs().sum()),by_year={int(y):float(v) for y,v in g.groupby(g.index.year).sum().items()},worst_365=float(g.rolling(365).sum().min())); print(c,O[f'Bitcoin, rule 2, {c}'])
on=look(.5,.12)[0]; fl=on.diff().fillna(0); O['Bitcoin switch days']=[(str(d.date()),'out' if v<0 else 'in') for d,v in fl[fl!=0].items()]; print(O['Bitcoin switch days']); O['Bitcoin neighbours']={K:look(K,.12)[2:] for K in(.25,.5,1.,1.5)}; print(O['Bitcoin neighbours']); on.to_csv(OUT+'fund_switch_daily.csv',header=['pair_on'],index_label='date')
noise=(f-f.rolling(60,center=True,min_periods=20).mean())['2022':].fillna(0).values; rows=[]        # noise of the calmer years since 2022: that of 2021 is several times larger
for lv,mon in [(l,k) for l in(0,-5,-12) for k in(3,6,12)]+[(l,36) for l in(2,3,4)]:
    k=round(mon*30.42); d=pd.date_range('2000-01-01',periods=200+k+365); p=np.r_[np.full(200,8.),np.full(k,float(lv)),np.full(365,8.)]; t=pd.Series(4.3,d); row=dict(funding=lv,months=mon)
    for nm,r in RU.items():
        Z=[]
        for i in range(301):
            q=pd.Series(p+(0 if i==0 else np.resize(noise[cb(len(noise),1,30,i)[0]],len(d))),d); o=r(q,t); a=S*((q-t-B)/365); G=S*gain(q,t,o,.12); G2=S*gain(q,t,o,.47); w=slice(d[200],d[-1]); Z.append([a[d[200]:d[199+k]].sum(),G[w].sum(),o[w].diff().abs().sum(),G2[w].sum()])
        Z=np.array(Z); row|={'always on, against T-bills':Z[0,0],f'{nm} saves':Z[0,1],f'{nm} share %':-100*Z[0,1]/Z[0,0],f'{nm} saves, noisy':Z[1:,1].mean(),f'{nm} noisy, 1 in 20':np.quantile(Z[1:,1],.05),f'{nm} saves at .47%':Z[0,3]}
    rows.append(row)
P=pd.DataFrame(rows); P.to_csv(OUT+'fund_paths.csv',index=False,float_format='%.2f'); print(P.round(2).T.to_string()); json.dump(O,open(OUT+'fund_final.json','w'),indent=1,default=float)
