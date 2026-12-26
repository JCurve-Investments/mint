"""Largest share of the account held at one company, day by day, from the team's own weights."""
import sys,os;P='/home/user/w/r/research/grand3/portfolio/code';sys.path.insert(0,P);os.chdir(P)
from designs import *
import json,inspect
O={};D=D20
# exchange coins and gold, MINT and GROWTH
w=day(W1).reindex(D);w0=day(btc_hold()).reindex(D);g=pd.Series(np.asarray(WG).reshape(-1)[-len(DAYS):] if np.asarray(WG).size==len(DAYS) else np.asarray(WG).mean(0).reshape(len(DAYS),-1).mean(1),DAYS).reindex(D)
O['weight ranges']=dict(btc_max=float(w0.max()),btc200_max=float(w.max()),gold_max=float(g.max()))
Rw=Rw1.reindex(D);G_=RG.reindex(D);O['fund weights max']=[float(Rw.max()),float(G_.max())]
want=_rs.want if '_rs' in globals() else None
import lib;rs=lib._rs;on=pd.Series(np.r_[0,rs.want.values[:-1]],rs.index).reindex(D,method='ffill').fillna(0)
# CORE: 60% trend account (half coin fund, half gold fund), idle money of the coin half in the reserve (gold half's idle money is in bills); 20% reserve; 10% crash dollars; 10% SHRIX
idle=.3*(1-Rw);res=(idle+.2)*on;coin=.6*.5*Rw+res/2;short=res/2;gold=.6*.5*G_;tb=(idle+.2)*(1-on)
O['CORE']=dict(coin_custodian_max=float(coin.max()),day=str(coin.idxmax())[:10],short_fund_max=float(short.max()),day_short=str(short.idxmax())[:10],gold_max=float(gold.max()),coin_mean=float(coin.mean()),short_mean=float(short.mean()),share_of_days_short_over_25=float((short>.25).mean()),coin_over_30=float((coin>.3).mean()),reserve_on=float(on.mean()),largest_any_mean=float(np.maximum(coin,np.maximum(short,gold)).mean()))
O['MINT exchange, mean coins held']=float(.5*w0.mean())
# SPREAD: coin half on exchange .25, coin fund .25, gold .5 x weights, reserve on idle fund money
R4w=Rw4.reindex(D);idle=.25*(1-R4w);res=idle*on;coin=.25*R4w+res/2;short=res/2;O['SPREAD']=dict(coin_fund=float(coin.max()),short_fund=float(short.max()),gold_two_vaults_each=float((.5*G_).max()/2),gold_fund_half_only=float(.25*G_.max()))
print(json.dumps(O,indent=1));json.dump(O,open('/home/user/w/r/research/grand3/review/minds/out/shares.json','w'),indent=1)
# CORE's real MINT-like risk at the exchange: expected yearly loss from failure at 1% a year

