"""Round 4, grid of the last two numbers: coins at the exchanges and the money trigger, plain and stressed."""
from c4_round3 import *
if __name__=="__main__":
    for kk in(.125,.16,.1875):
        for tr in(.03,.04,.05,.06):
            for nm,e in(('',{}),(' stressed',dict(hair=.8,mm=.05))): add(f'S-2 k{kk} fund2 trigger {100*tr:.0f}{nm}',2,2,2,24,kap=kk,trig=tr,settle=1,**(TWO|e))
    for tr in(.05,): add(f'S-3 k0.16 fund2 trigger 5',3,2,2,24,kap=.16,trig=tr,settle=1,**TWO); add(f'S-2 k0.16 own2 trigger 5',2,2,2,24,kap=.16,trig=tr,settle=1); add(f'S-2 k0.16 own2+fund1 trigger 5',2,3,2,24,kap=.16,trig=tr,settle=1,**dict(keep=(2*PW+PB)/3,fs=.0008,cfee=.0025/3)); add('S-2 k0.16 own2 trigger 5, coin fee .40',2,2,2,24,kap=.16,trig=tr,settle=1,fs=.004); add('S-2 k0.16 fund2 trigger 5 weekly check',2,2,2,168,kap=.16,trig=tr,settle=1,**TWO); add('S-1 k0.16 fund2 trigger 5',1,2,2,24,kap=.16,trig=tr,settle=1,**TWO)
    d=pd.DataFrame(T_); d['moves a year']=d.transfers_week*52.14; d.to_csv(OUT+'designs_round4b.csv',index=False,float_format='%.4f'); print(d[['design','income','L','score','actions_week','moves a year','forced_since_2015','forced_worst_hour']].round(4).to_string())
