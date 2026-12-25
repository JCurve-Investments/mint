"""Round 1: coins, not cash, as the margin."""
from c1_designs import *; import c1_designs as C
if __name__=="__main__":
    TWO=dict(keep=PB,fs=.0005,cfee=.0025)
    for n in(2,3):
        for k in(.06,.09,.125,.16,.19): add(f'H-{n} k{k} own2',n,2,2,24,kap=k)
    for k in(.09,.125,.16): add(f'H-2 k{k} fund2',2,2,2,24,kap=k,**TWO); add(f'H-2 k{k} own1+fund1',2,2,2,24,kap=k,keep=(PW+PB)/2,fs=.0008,cfee=.00125); add(f'H-2 k{k} own2+fund1',2,3,2,24,kap=k,keep=(2*PW+PB)/3,fs=.0008,cfee=.0025/3)
    for ev in(168,): add('H-2 k0.125 own2 weekly check',2,2,2,ev,kap=.125)
    d=pd.DataFrame(T_); d['round']=1; d.to_csv(OUT+'designs_round1.csv',index=False,float_format='%.4f'); print(d[['design']+[c for c in d if c.startswith('L')]+['exchange_mean','income','income_worst_cell','keeper_cost','fail_cost_1','forced_worst_hour','score']].round(2).to_string())
