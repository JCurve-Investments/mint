"""Round 2: attack the winner of round 1 (H-2 k.16, two US funds), look for the root, repair."""
import c1_designs as C; from c1_designs import *; O={}
TWO=dict(keep=PB,fs=.0005,cfee=.0025)
w0=WB; IN=(WB>0); TC=np.where(IN,.75,0.); sw=np.repeat(K.switch(MK['real'],.06,7),4)>0
if __name__=="__main__":
    print('--- lags, haircut, margin rule, trigger')
    for nm,k in {'base':{}, 'dollars only weekly':dict(uevery=168),'dollars every 72 h':dict(uevery=72),'haircut 80%':dict(hair=.8),'haircut 60%':dict(hair=.6),'maintenance 5%':dict(mm=.05),'maintenance 10%':dict(mm=.10),'trigger 2 points':dict(trig=.02),'trigger 3 points':dict(trig=.03),'trigger 5 points':dict(trig=.05),'trigger 3 + haircut 80% + maintenance 5%':dict(trig=.03,hair=.8,mm=.05)}.items():
        for kap in(.125,.16,.19): add(f'H-2 k{kap} fund2 | {nm}',2,2,2,24,kap=kap,**(TWO|k))
    d=pd.DataFrame(T_); d.to_csv(OUT+'attack_margin.csv',index=False,float_format='%.4f'); C.T_.clear()
    print('--- bare leg: worst fall over H hours from every hour since October 2015, times the largest short of one exchange')
    c=hh.c['2015-10-01':]; lo=hh.l['2015-10-01':]
    for H in(1,4,24,72,89):
        m=(lo[::-1].rolling(H).min()[::-1].shift(-1)/c-1).dropna(); r=dict(one_in_100=100*float(m.quantile(.01)),one_in_1000=100*float(m.quantile(.001)),worst=100*float(m.min()),when=str(m.idxmin())); r|={f'points on {q}':float(-q*m.quantile(.001)*100) for q in(.375,.1875,.125)}; O[f'bare {H} h']=r; print(H,clean(r))
    print('--- smaller or conditional pair')
    for nm,cs in {'T pair only while in trend':TC,'T6 also when funding above 6%':np.where(IN|sw,.75,0.)}.items():
        for n in(2,3): add(f'H-{n} k0.16 fund2 {nm}',n,2,2,24,kap=.16,cs=cs,trig=.03,**TWO)
        add(f'H-2 k0.16 own2 {nm}',2,2,2,24,kap=.16,cs=cs,trig=.03); add(f'H-2 k0.16 own2 {nm} coin fee .40',2,2,2,24,kap=.16,cs=cs,trig=.03,fs=.004)
    for c in(.6,.5,.375): add(f'H-2 k0.16 fund2 pair{c}',2,2,2,24,kap=.16,c=c,trig=.03,**TWO)
    d=pd.DataFrame(T_); d.to_csv(OUT+'designs_round2.csv',index=False,float_format='%.4f'); print(d[['design']+[c for c in d if c.startswith('L')]+['total_loss_trend_out','exchange_mean','income','I 3% 2020','I 3% 2022','I real 2020','I real 2022','keeper_cost','fail_cost_1','score']].round(2).to_string()); save('attack',O)
