"""Round 4: fewer moves of money."""
from c4_round3 import *
if __name__=="__main__":
    for tr in(.02,.03,.05): add(f'S-2 half fund2, trigger {100*tr:.0f}',2,2,2,24,kap=.1875,trig=tr,settle=1,**TWO)
    add('S-3 half fund2, trigger 3',3,2,2,24,kap=.1875,trig=.03,settle=1,**TWO); add('S-2 half own2, trigger 3',2,2,2,24,kap=.1875,trig=.03,settle=1); add('S-2 half own2, trigger 3, coin fee .40',2,2,2,24,kap=.1875,trig=.03,settle=1,fs=.004)
    add('S-2 k0.16 fund2, trigger 3',2,2,2,24,kap=.16,trig=.03,settle=1,**TWO)
    for e in(dict(hair=.8,mm=.05),dict(uevery=72),dict(uevery=168)): add('S-2 half fund2, trigger 3 '+str(e),2,2,2,24,kap=.1875,trig=.03,settle=1,**(TWO|e))
    add('S-2 half fund2, trigger 3, check once a week',2,2,2,168,kap=.1875,trig=.03,settle=1,**TWO)
    d=pd.DataFrame(T_); d['moves a year']=d.transfers_week*52.14
    for z in(2,5):
        for a_ in(10000,50000,250000): d[f'${z} at {a_//1000}k']=100*d['moves a year']*z/a_
    d.to_csv(OUT+'designs_round4.csv',index=False,float_format='%.4f'); print(d[['design']+[c for c in d if c.startswith('L')]+['exchange_mean','exchange_largest','income','income_worst_cell','orders_week','transfers_week','actions_week','moves a year','$2 at 10k','$5 at 10k','$5 at 50k','score']].round(2).to_string())
