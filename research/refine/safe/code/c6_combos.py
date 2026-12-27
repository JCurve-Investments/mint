"""GROWTH (.9 of MINT + 200-day, .10 crash dollars) and CORE: where the crash dollars stand; candidates, daily; final design table."""
from c4_round3 import *; O={}
FIN=dict(kap=.16,trig=.05,settle=1,fs=.0005,cfee=.0025)
dly=FB.daily(); TB=dly['T-bills']; KC=dly['crash orders cautious']; D=TB.index; dly=dly['2020':]
B2,_,_,_=FB.long200(MK['3%']); W2,G2=np.nan_to_num(B2['wb']),np.nan_to_num(B2['wg']); REC2={f:K.ledger(M,W2,G2,'recorded').total for f,M in MK.items()}
def fin(wb,wg,f,off=0,**k): return run(MK[f],wb,wg,every=24,off=off,coll=2,**(FIN|k))
if __name__=="__main__":
    print('stressed weekly check, forced:',[int(run(MK['real'],WB,WG,every=168,off=o,coll=2,**(FIN|dict(hair=.8,mm=.05)))[0].forced['2015-10':].sum()) for o in range(0,168,7)])
    # ---- final table, record included
    r=[{f:run(M,WB,WG,flat=.125,coll=1,fp=.0005,fs=0.) for f,M in MK.items()}]; r=[{f:(x[f][0],REC[f]) for f in x} for x in r]; rec=measure('RECORD (one exchange, coins and cash)',1,0,1,r); rec['round']=-1; al=[pd.DataFrame([rec])]
    for i,n in enumerate(('0','1','2','3','4','4b')): x=pd.read_csv(OUT+f'designs_round{n}.csv'); x['round']=n; al.append(x)
    a=pd.concat(al,ignore_index=True); a=a.drop_duplicates('design'); st=a.design.str.contains('stressed|hair'); a=a[~st].reset_index(drop=True); a['out_by_rule']=(a.forced_worst_hour>0)|((a.every==1)&a.design.str.startswith(('O-','H-','S-'))); a['repair']=~a['round'].isin([-1,'0']); ok=a[~a.out_by_rule]; a['on_frontier']=False; a.loc[frontier(ok),'on_frontier']=True; a['chosen']=a.design=='S-2 k0.16 fund2 trigger 5'
    a.drop(columns=[c for c in a if c.startswith('$') or c=='moves a year']).to_csv(OUT+'designs.csv',index=False,float_format='%.4f'); ok=a[~a.out_by_rule]; print(len(a),'designs'); print(ok.sort_values('score',ascending=False)[['design','income','L','score','actions_week','on_frontier']].head(24).round(3).to_string()); print('FRONTIER',a[a.on_frontier].sort_values('L')[['design','income','L','score']].round(2).to_string()); print(rec)
    ref=ok.index[ok.chosen][0]; W={}
    for nm,v in ({f'price {l}, exchange {p}%':scores(ok,l,p) for l in(0,.005,.01,.02,.05) for p in(.5,1,3)}|{'50% back':scores(ok,back=1),'own wallet .1%':scores(ok,kp=np.where(ok.design.str.contains('own'),.2,1.)),'own wallet 2%':scores(ok,kp=np.where(ok.design.str.contains('own'),4.,1.))}|{f'only {c}':scores(ok,cell=c) for c in('3% 2020','3% 2022','real 2020','real 2022')}).items(): W[nm]=[ok.design[v.idxmax()],float(v.max()-v[ref])]; print(nm,W[nm])
    O['winner under other prices, and how far the chosen one is behind']=W
    # ---- crash dollars
    yr=lambda s:36500*float(s.mean()); O['crash orders, points a year over T-bills on their 10%']={w:yr((KC-.1*TB)[p:'2025-06-26']) for w,p in(('2020','2020'),('2022','2022'))}; print(O['crash orders, points a year over T-bills on their 10%'])
    kinc=np.mean(list(O['crash orders, points a year over T-bills on their 10%'].values())); T2=[]
    for nm,n,dual,on in(('separate dollars, one exchange',1,0,1),('separate dollars, two exchanges',2,0,1),('separate dollars, three exchanges',3,0,1),('same dollars back the short, one',1,1,1),('same dollars back the short, two',2,1,1),('same dollars back the short, three',3,1,1),('no crash orders, two exchanges',2,0,0)):
        k=dict(kap=.06/.9,dol=.10/.9,trig=.02/.9) if dual else {}; I=[];F=[]
        for off in range(24):
            x={f:fin(W2,G2,f,off,**k) for f in MK}; F.append(x['real'][0].forced['2015-10':].sum()); I.append(np.mean([36500*(x[f][1][p:'2025-06-26']-REC2[f][p:'2025-06-26']).mean() for f in MK for p in('2020','2022')]))
        o=fin(W2,G2,'real',0,**k)[0]['2015-10-01':]; L=losses(o.coins.values,o.perp.values,o.cash_ex.values,o.coins_ex.values,n,2); av=lambda q:float(q['2020':].mean()); u=o.cash_ex.clip(upper=0)*.9; have=((.10+u)/.10).clip(0,1) if dual else 1.+0*u; hd=have[have.index.hour==0]; hd.index=hd.index.normalize(); lost=36500*float(((1-hd.reindex(D).fillna(1))*(KC))['2020':'2025-06-26'].mean())
        D_=10. if on else 0.; l=dict(a=.9*L['a_fails_FTX_week'].max()+D_/n+(2*(n-1)/n if on else 0),b=.9*L['b_fails_on_50pct_day'].max()+(D_-5.5*on)/n+5.5*on,c=.9*L['c_short_closed_in_crash'].max()+5.5*on,d=.9*L['d_up_50pct'].max(),e=.9*L['e_keeper_lost'].max()); ex=.9*100*av(o.cash_ex.clip(lower=0)+o.coins_ex)+D_
        i=.9*np.mean(I)+(kinc-lost if on else 0.); Lm=max(l.values()); kc=100*PB*.9*av(o.coins-o.coins_ex); q=dict(design='GROWTH: '+nm,income=i,exchange_mean=ex,fail_cost_1=.01*ex,keeper_cost=kc,L=Lm,**{'L_'+z:v for z,v in l.items()},forced=float(np.mean(F)),forced_worst_hour=int(max(F)),crash_income_lost=lost,score=i-.01*ex-kc-.01*Lm); T2.append(q); print({z:(round(v,2) if not isinstance(v,str) else v) for z,v in q.items()})
    H=FB.mixes()[2]; wc=H.wb_c['2020':]; cust=.3*wc+(.2+.3*(1-wc))*H.res_open['2020':]/2; O['CORE largest with one Bitcoin custodian / short fund / gold']=[100*float(cust.max()),100*float(((.2+.3*(1-wc))*H.res_open['2020':]/2).max()),100*float(.3*H.wg_c.max())]
    for nm,n,q_ in(('crash dollars at one exchange, one custodian each',1,1),('crash dollars at one exchange, two custodians each',1,2),('crash dollars at two, two custodians each',2,2),('crash dollars at three, two custodians each',3,2),('no crash orders, two custodians each',0,2)):
        g_=O['CORE largest with one Bitcoin custodian / short fund / gold']; l=dict(a=10/n+2*(n-1)/n if n else 0,b=4.5/n+5.5 if n else 0,e=max(g_[0]/q_,g_[2]/q_),short_fund=g_[1],shrix=10.); i=kinc if n else 0.; Lm=max(l.values()); ex=10. if n else 0.; T2.append(dict(design='CORE: '+nm,income=i,exchange_mean=ex,fail_cost_1=.01*ex,keeper_cost=100*PB*float(cust.mean()),L=Lm,**{'L_'+z:v for z,v in l.items()},score=i-.01*ex-100*PB*float(cust.mean())-.01*Lm)); print({z:(round(v,2) if not isinstance(v,str) else v) for z,v in T2[-1].items()})
    pd.DataFrame(T2).to_csv(OUT+'crash_dollars.csv',index=False,float_format='%.4f')
    save('combos',O)
