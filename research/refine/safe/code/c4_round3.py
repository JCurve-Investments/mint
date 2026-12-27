"""Round 3: last attacks on H-2 with half of the pair's coins at the exchanges; the rule over all prices; GROWTH and CORE."""
import c1_designs as C, safelib as Z; from c1_designs import *; O={}
TWO=dict(keep=PB,fs=.0005,cfee=.0025); BEST=dict(kap=.1875,trig=.03)
def runs_(M_,wb,wg,offs=range(24),**k): return [{f:run(M,wb,wg,every=24,off=o,coll=2,**(BEST|dict(fs=.0005,cfee=.0025)|k)) for f,M in M_.items()} for o in offs]
if __name__=="__main__":
    for n in(2,3): add(f'H-{n} half fund2',n,2,2,24,**(BEST|TWO)); add(f'H-{n} half own2',n,2,2,24,**BEST); add(f'H-{n} half own2+fund1',n,3,2,24,**(BEST|dict(keep=(2*PW+PB)/3,fs=.0008,cfee=.0025/3)))
    add('H-1 half fund2',1,2,2,24,**(BEST|TWO)); add('H-2 half own2, coin fee .40',2,2,2,24,**(BEST|dict(fs=.004)))
    add('H-2 half fund2, sweep every hour',2,2,2,1,**(BEST|TWO))
    d=pd.DataFrame(T_); d.to_csv(OUT+'designs_round3.csv',index=False,float_format='%.4f'); print(d[['design']+[c for c in d if c.startswith('L')]+['total_loss_50pct_fall','total_loss_trend_out','exchange_mean','exchange_largest','income','income_error','I 3% 2015','I real 2015','keeper_cost','fail_cost_1','cagr2020','fall2020','orders_week','transfers_week','score']].round(2).to_string())
    # ---- the rule over all prices, all rounds
    al=[]
    for i in range(4): x=pd.read_csv(OUT+f'designs_round{i}.csv'); x['round']=i; al.append(x)
    a=pd.concat(al,ignore_index=True); a['out_by_rule']=(a.forced_worst_hour>0)|((a.every==1)&a.design.str.startswith(('O-','H-'))); a['repair']=a['round']>0; ok=a[~a.out_by_rule]; a['on_frontier']=False; a.loc[frontier(ok),'on_frontier']=True; a.to_csv(OUT+'designs.csv',index=False,float_format='%.4f'); ok=a[~a.out_by_rule]
    print(ok.sort_values('score',ascending=False)[['design','income','L','score','actions_week','on_frontier']].head(16).round(3).to_string()); print('FRONTIER',a[a.on_frontier].sort_values('L')[['design','income','L','score']].round(2).to_string())
    pr={}
    for lam in(0,.005,.01,.02,.05):
        for p in(.5,1,3): pr[f'price {lam}, exchange {p}%']=scores(ok,lam,p)
    pr|={'50% back':scores(ok,back=1),'own wallet .1%':scores(ok,kp=np.where(ok.design.str.contains('own'),.2,1.)),'own wallet 2%':scores(ok,kp=np.where(ok.design.str.contains('own'),4.,1.))}|{f'only {c}':scores(ok,cell=c) for c in('3% 2020','3% 2022','real 2020','real 2022')}
    ref=ok.index[ok.design=='H-2 half fund2'][0]; O['winner under other prices']={k:dict(best=ok.design[v.idxmax()],score=float(v.max()),behind=float(v.max()-v[ref])) for k,v in pr.items()}; [print(k,clean(v)) for k,v in O['winner under other prices'].items()]
    # ---- joint failure
    r=run(MK['real'],WB,WG,coll=2,**(BEST|dict(fs=.0005,cfee=.0025)))[0]['2015-10-01':]; sh=(-r.perp).clip(lower=0); j=lambda A,Kc:100*(A.clip(lower=0)+Kc+(sh-Kc).clip(lower=0)*.25)
    O['both exchanges fail, bare leg -25%']=dict(H=dict(mean=float(j(r.cash_ex,r.coins_ex).mean()),largest=float(j(r.cash_ex,r.coins_ex).max())),X=dict(mean=41.,largest=float(100*(r.coins+.025).max()))); O['dollars at the exchanges (H)']=dict(mean=float(100*r.cash_ex.clip(lower=0).mean()),q99=float(100*r.cash_ex.quantile(.99)),largest=float(100*r.cash_ex_max.max())); O['bare after one of two fails, points of account']=float(100*((sh-r.coins_ex).clip(lower=0)/2).max())
    # ---- short closed by the exchanges, nobody awake
    x=hh['2015-10-01':]; dy=x.index.normalize(); st=x.o.groupby(dy).transform('first').values; lo,c=x.l.values,x.c.values; w=pd.Series(r.perp,r.index).reindex(x.index,method='ffill').values; kc=pd.Series(r.coins_ex,r.index).reindex(x.index,method='ffill').values; A={}
    for lev in(.15,.25):
        hit=np.flatnonzero(lo<=st*(1-lev)); first=pd.Series(hit).groupby(dy[hit]).first().values
        for H in(1,4,24):
            R=[]
            for i in first:
                if w[i]>=0: continue
                px=st[i]*(1-lev); e=min(i+H,len(x)-1); b=-w[i]; R.append((str(x.index[i]),100*b*(c[e]/px-1),100*max(b-kc[i],0)*(c[e]/px-1),100*b*(lo[i:e+1].min()/px-1)))
            q=pd.DataFrame(R,columns=['t','all','coins_sold','low']); A[f'-{100*lev:.0f}%, back after {H} h']=dict(days=len(q),mean=float(q['all'].mean()),worst=float(q['all'].min()),worst_if_exchange_coins_sold=float(q.coins_sold.min()),mean_if_sold=float(q.coins_sold.mean()),worst_moment=float(q.low.min()))
    O['short closed in a crash']=A; [print(k,clean(v)) for k,v in A.items()]
    # ---- higher highs: Coinbase, Binance coin, Binance mark or contract
    cb=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True); h1=pd.read_parquet(f'{RAW}/refine_intel/h1.parquet'); h1=h1[h1.s=='BTC']; h1.index=pd.to_datetime(h1.t.astype('int64'),unit='ms'); f=lambda z,hi,cl:(z[hi]/z[cl]).where(lambda v:v<1.6); m=pd.concat([f(cb,'high','close'),f(h1[~h1.index.duplicated()],'h','c'),x.h/x.c],axis=1); m=m[m.index<END].max(axis=1); old=hh.h.copy(); hh['h']=np.maximum(hh.h,hh.c*m.reindex(hh.index).fillna(1.)); Z._H.clear()
    fc=[int(run(MK['real'],WB,WG,coll=2,every=24,off=o,**(BEST|dict(fs=.0005,cfee=.0025)|e))[0].forced['2015-10':].sum()) for e in({},dict(hair=.8,mm=.05)) for o in range(24)]; O['forced closings with the highest of all venues, plain / with 80% value and 5% demand']=[sum(fc[:24]),sum(fc[24:])]; hh['h']=old; Z._H.clear()
    lv={}
    for kk in(.125,.16,.1875): 
        s=0.375; need=lambda hair,mm:(kk*hair-mm*s)/(s*(1+mm)-kk*hair); lv[str(kk)]=dict(plain=100*need(.95,.01),stressed=100*need(.8,.05))
    O['rise in one go that closes a full short, by coins at the exchanges']=lv; O['cash margin of a third closes at']=100*(1/3-.01)/1.01
    # ---- fixed cost of moving money
    b=d[d.design=='H-2 half fund2'].iloc[0]; y=float(b.transfers_week)*52.14; O['moves a year (both exchanges)']=y; O['points a year for moves at $2 / $5 each']={a_:[100*y*z/a_ for z in(2,5)] for a_ in(10000,50000,250000)}
    print(clean({k:v for k,v in O.items() if k not in('winner under other prices','short closed in a crash')})); save('round3',O)
