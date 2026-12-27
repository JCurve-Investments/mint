"""Pair holder steps out when the contract falls x under its normal premium to the coin and steps back in at normal (or after 48 h). usage: burst.py FROM TO [final]"""
import sys;from pair import *
def events(c,a,b,x,dl,back=.1,hold=2880):
    t0,ex,pr=series(c,a,b);T=len(ex);F=cumfund(c,t0,T);exf=pd.Series(ex).ffill(limit=5).values
    n0=pd.Series(pr[::5]).rolling(288,min_periods=100).median().shift(1).values;dv=np.repeat(n0,5)[:T]-pr;H=np.flatnonzero(dv>x);t=1440;E=[]
    while True:
        k=np.searchsorted(H,t)
        if k>=len(H) or H[k]+hold+20>=T: break
        t=H[k];w=np.flatnonzero(dv[t+1:t+hold]<back*x);u=t+1+(w[0] if len(w) else hold-1)
        E.append((c,t0+t*60000,u-t,len(w)>0,1e4*(exf[u+dl]-exf[t+dl]),-1e4*(F[u+dl]-F[t+dl]),1e4*dv[t]));t=u+1
    return E,T/1440
def main(a,b,cells):
    O=[]
    for x,dl,cost in cells:
        E=[];n=0
        for c in C:
            try: e,days=events(c,a,b,x,dl)
            except Exception as er: print(c,er);continue
            E+=e;n+=1
        e=pd.DataFrame(E,columns='c ts mins back gap fund depth'.split()).dropna();e['net']=e.gap+e.fund-cost;e['d']=e.ts//86400000
        dd=e.groupby('d').net.sum()/n;yr=days/365.25;z=e.groupby('d').net.mean();be=e[e.c.isin(['BTC','ETH'])]
        O.append(dict(x=x,delay=dl,cost=cost,events=len(e),days=len(z),net_day=z.mean(),se=z.std()/len(z)**.5,pts_on_pair_money=dd.sum()/100/yr,se_pts=dd.std()*len(dd)**.5/100/yr,no5=(dd.sum()-dd.nlargest(5).sum())/100/yr,worst=e.net.min(),share_pos=(e.net>0).mean(),pts_btc_eth=be.net.sum()/2/100/yr,ev_btc_eth=len(be)))
    O=pd.DataFrame(O);print(a,b);print(O.round(2).to_string(index=False));return O,e
if __name__=='__main__':
    a,b=sys.argv[1:3];cells=[(.01,1,34),(.01,1,68),(.01,2,34),(.01,5,34),(.02,1,34),(.005,1,34),(.005,1,68),(.005,2,34)]
    O,_=main(a,b,cells);O.to_csv(OUT+f'burst_{a}_{b}.csv',index=False,float_format='%.3f')
    _,e=main(a,b,[(.01,1,34)]);print(e.groupby('c').net.agg(['size','mean','sum']).round(0).T.to_string());print(e.groupby(pd.to_datetime(e.ts,unit='ms').dt.strftime('%Y-%m')).net.agg(['size','sum']).round(0).T.to_string())
