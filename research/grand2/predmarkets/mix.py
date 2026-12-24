"""MINT (regulated version, research/grand2/reserves/out/daily.csv) with part of the money in R3 (fills up to 100 contracts), full and halved; later block"""
import pandas as pd,numpy as np,json,os
H=os.path.dirname(os.path.abspath(__file__)); m=pd.read_csv(H+'/../reserves/out/daily.csv',parse_dates=['date']).set_index('date').mint_regulated
d=pd.read_csv(H+'/out/daily.csv',parse_dates=['date']).set_index('date'); L=d[d.block=='late'].pnl_per_10000; m=m.reindex(L.index).fillna(0); f=lambda r:dict(yearly=((1+r).prod()**(365.25/len(r))-1)*100,worst_fall=((1+r).cumprod()/np.maximum(1,(1+r).cumprod().cummax())-1).min()*100,sharpe=r.mean()/r.std()*365**.5)
R=[dict(whole_account='any',share='MINT alone',edge='',**f(m))]
for W in(25000,50000,100000):
    for w in(.1,.2,.4):
        for k,lab in((1.,'as measured'),(.5,'halved')):
            cash=W*w; scale=min(1,cash/4800); R.append(dict(whole_account=W,share=w,edge=lab,**f((1-w)*m+L*k*scale/W)))   # 4,800 dollars carries the bids of 100 contracts at the busiest time
R=pd.DataFrame(R);print('weekly correlation %.2f'%np.corrcoef(m.resample('W').sum(),L.resample('W').sum())[0,1]);print(R.round(2).to_string(index=False));R.to_csv(H+'/out/mix.csv',index=False,float_format='%.3f')
