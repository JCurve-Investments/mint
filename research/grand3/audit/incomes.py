"""BAYES and rivals, one expert each, on MINT's own incomes (files named in learn.py) and on the crash orders and fund reserve kept today."""
import pandas as pd,numpy as np,json
from scipy.stats import norm
from own import stat
import importlib.util,sys,io,contextlib
src=open('single.py').read().split("O={}")[0];exec(src)     # the rules only
rd=lambda p:pd.read_csv(p,index_col=0,parse_dates=True)
a=rd('/home/user/w/run/front/candidate_daily.csv');g=rd('/home/user/w/run/front/regulated_daily.csv');f=rd('/home/user/w/r/research/grand2/forced/out/daily.csv');f2=rd('/home/user/w/r/research/grand2/forced2/out/daily.csv');rs=rd('/home/user/w/r/research/grand2/reserves/out/daily.csv')
ser={'funding book':a['income book']-a['T-bills'],'regulated reserve':g['regulated reserve']-a['T-bills'],'crash dips F':f['net'],'crash orders, coin pairs':f2['b_coin_pairs_unhedged'],'fund reserve':rs['reserve_funds_50k']-rs['tbill'],'catastrophe fund':rs['catastrophe_fund']-rs['tbill']}
RU2=dict(RU);
for p,q in ((.05,.05),(.1,.05),(.1,.2),(.2,.1),(.2,.2),(.4,.4)): RU2[f'BAYES 95% prior {p} drift {q}']=lambda x,D,p=p,q=q:bay(x,D,.95,p,q)
RU2['BAYES 90%']=lambda x,D:bay(x,D,.9)
O={}
for n,x in ser.items():
    x=x.dropna();x=x[x.index<'2025-07-01'];D=int((x.index<'2022-01-01').sum());v=x.values;e=(v/v[:D].std())[:,None];o={'hold':stat(v[D:]),'history days':D}
    for k,r in RU2.items():
        A=r(e,D)[:,0];y=A*v;o[k]=dict(pts=stat(y[D:])['pts'],se=stat(y[D:])['se'],lost=stat((y-v)[D:]),on=round(float(A[D:].mean()),2))
    O[n]=o;print(n,o['hold'],D);[print('   ',k,o[k]['pts'],o[k]['se'],'less hold',o[k]['lost']['pts'],o[k]['lost']['se'],'on',o[k]['on']) for k in RU2]
json.dump(O,open('out/incomes.json','w'),indent=1)
