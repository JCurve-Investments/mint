"""Descriptive work after the look: real-cost restatement, oracles, yearly slopes, Kalshi against the survey."""
from design3 import *; import nowcast
O={}
real=lambda A,i,b,c:(fee(c)+(1.0 if c=='BTC' else 10.))          # quotes measured on six 2023 days: half spread about .1bp one to two minutes after
per=(('2017-19',pd.Timestamp('2017-08-17',tz='UTC'),pd.Timestamp('2020-01-01',tz='UTC')),('2020-22',pd.Timestamp('2020-01-01',tz='UTC'),SPLIT),('2023-25',SPLIT,pd.Timestamp('2025-07-01',tz='UTC')))
for c in ('BTC','PAXG'):
    A=arr(c)
    for f in ('CPI','NFP','claims','other'):
        _,m=rows(c,f)
        for lab,a,b in per:
            q=m[(m.t>=a)&(m.t<b)&(m.s!=0)].reset_index(drop=True)
            if len(q)<10: continue
            y=(q.t.iloc[-1]-q.t.iloc[0]).days/365.25; o={}
            for h in (1,5,60):
                x=-np.sign(q.s).values*ret(A,q.i,-1,h); k=real(A,q.i,-1,c); g=cl(x,q.t); pf=np.abs(ret(A,q.i,-1,h)); sd=np.nanstd(x-k)
                o[h]=dict(oracle_gross=g[0],se=g[1],oracle_net=g[0]-k,pts=(g[0]-k)*len(q)/y/100,sharpe=float((g[0]-k)/sd*(len(q)/y)**.5),direction_known_net_pts=float(np.nansum(np.maximum(pf-k,0))/y/100),hit=float((x>0).mean()))
            O[f'oracle_{c}_{f}_{lab}']=dict(n=len(q),a_year=len(q)/y,out_after_minutes=o); print(c,f,lab,len(q),{h:' '.join(f'{z}={w:.1f}' for z,w in v.items()) for h,v in o.items()})
A=arr('BTC'); G=arr('PAXG')
for f in ('CPI','NFP'):
    _,m=rows('BTC',f)
    for y in range(2018,2026):
        q=m[m.t.dt.year==y]; w=' '
        if len(q)<6: continue
        a=np.polyfit(q.s,ret(A,q.i,-1,1),1)[0]; r=np.corrcoef(q.s,ret(A,q.i,-1,1))[0,1]; d=np.polyfit(q.s,ret(A,q.i,1,60),1)[0]; g=np.polyfit(q.s,ret(G,q.i,-1,1),1)[0] if y>2020 else np.nan
        O[f'year_{f}_{y}']=[float(a),float(r),float(d),float(g)]; print(f,y,len(q),'BTC first minute per unit %.0f (corr %.2f), next hour %.0f; gold token %.0f'%(a,r,d,g))
# restated later-period results at measured cost
H=json.load(open('out/holdout.json'))
for k in ('H1','H1b','H3','H8'): print(k,'net at measured cost %.1f (%.1f)'%(H[k]['gross']-11,H[k]['gross_se'])); O['real_'+k]=H[k]['gross']-11
print('H6 at contract cost .05% a side + 1bp half spread:',H['H6']['gross']-12)
# Kalshi
C=e[e.name.isin(['cpi','core_cpi'])]
for ser,nm in (('KXCPI','cpi'),('KXCPICORE','core_cpi')):
    if not os.path.exists(P+f'kal/{ser}_c.json'): continue
    k=nowcast.kal(ser,.1).dropna(subset=['k0']); r=C[C.name==nm][['day','t','a','f']].sort_values('t'); k['close']=pd.to_datetime(k.close,utc=True); k=pd.merge_asof(k.sort_values('close').assign(close=lambda q:q.close.astype('datetime64[ns, UTC]')),r.assign(t=r.t.astype('datetime64[ns, UTC]')),left_on='close',right_on='t',direction='forward',tolerance=pd.Timedelta('2D')).dropna(subset=['t']).drop_duplicates('t')
    k=k.merge(nowcast.cle(list(k.day)),on='day'); nc=k['nc' if nm=='cpi' else 'ncc']; gap=k.k0-k.f; sur=k.a-k.f; i=ix(k.t); f1=ret(A,i,-1,1)
    v=slope(gap,sur,k.t); print(ser,len(k),str(k.day.min()),str(k.day.max()),'rmse kalshi %.3f survey %.3f nowcast %.3f'%tuple(((z-k.a)**2).mean()**.5 for z in (k.k0,k.f,nc)),'gap->surprise',np.round(v,2),'nowcast gap->surprise',np.round(slope(nc-k.f,sur,k.t),2),'nowcast-kalshi -> a-kalshi',np.round(slope(nc-k.k0,k.a-k.k0,k.t),2))
    print('   first minute on (a-survey) R2 %.2f, on (a-kalshi) R2 %.2f'%(slope(sur,f1,k.t)[3],slope(k.a-k.k0,f1,k.t)[3]),'against the gap, -5 to +1:',np.round(cl(-np.sign(gap)*ret(A,i,-5,1),k.t),1),'-5 to +60',np.round(cl(-np.sign(gap)*ret(A,i,-5,60),k.t),1),'sign hit',float((np.sign(gap)==np.sign(sur))[(sur.abs()>.01)].mean()),int((sur.abs()>.01).sum()))
    pre=slope(gap,ret(A,i,-1440,-5),k.t); w=slope((k.k0-k.k120),ret(A,i,-1440*5,-5),k.t) if 'k120' in k else None; print('   day before on gap',np.round(pre,1),' week drift of Kalshi vs Bitcoin',np.round(w,1) if w else '')
    big=gap.abs()>.05; print('   |gap|>.05:',int(big.sum()),'surprise same sign',float((np.sign(gap)==np.sign(sur))[big].mean()) if big.any() else None,'zero',float((sur.abs()<.01)[big].mean()))
    O['kalshi_'+nm]=dict(n=len(k),rmse_kalshi=float(((k.k0-k.a)**2).mean()**.5),rmse_survey=float(((k.f-k.a)**2).mean()**.5),rmse_nowcast=float(((nc-k.a)**2).mean()**.5),gap_to_surprise=[float(z) for z in v],trade_m5_p1=[float(z) for z in cl(-np.sign(gap)*ret(A,i,-5,1),k.t)],trade_m5_p60=[float(z) for z in cl(-np.sign(gap)*ret(A,i,-5,60),k.t)])
json.dump(O,open('out/after.json','w'),indent=0)
