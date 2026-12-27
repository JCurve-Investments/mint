"""Daily parts in one file: trend in exchange and fund form, reserve, bills, crash orders, thin orders in dollars by size, Kalshi in dollars. Nothing after 30 June 2025."""
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,'/home/user/w/r/research/grand3/portfolio/code')
import json,io,contextlib
from lib import *
OUT='/home/user/w/r/research/grand3/smallbook/out/'
P=pd.read_csv('/home/user/w/r/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True);IX=P.index
R1=reg_acct(reg_w(),RG,idle=BL)
c=pd.read_csv('/home/user/w/r/research/grand3/crash/out/daily_cd.csv',index_col=0,parse_dates=True);b=pd.read_csv('/home/user/w/r/research/grand3/crash/out/daily_bo.csv',index_col=0,parse_dates=True)
S=pd.DataFrame(dict(mint=P.MINT,trend_ex=P['MINT + 200-day'],trend_fund=R1.reindex(IX),reserve=RES.reindex(IX),bills=BL.reindex(IX),crash_b=b.b_C.reindex(IX).fillna(0),crash_c=c.c_C.reindex(IX).fillna(0)))
z=pd.concat([pd.read_parquet(f'/home/user/w/data/r3/thinpairs/fills_{t}.parquet') for t in('confirm','design')]);I=pd.concat([pd.read_csv(f'/home/user/w/r/research/grand3/thinpairs/out/months_{t}.csv',index_col=0) for t in('confirm','design')]);use=sorted(I.index[I.pairs>=20]);z=z[z.m.isin(use)];d=pd.to_datetime(z.t//86400*86400,unit='s')
for A in(5000,10000,25000,50000,100000,250000):
    for n,k in(('',z.top20),('_shut',z.top20&~z.gate),('_USDC',z.top20&(z.q=='USDC')),('_USDC_shut',z.top20&(z.q=='USDC')&~z.gate)):
        S[f'thin{n}_{A}']=((np.minimum(.1*A/20,.5*z.under)*z.net/100)[k].groupby(d[k]).sum()).reindex(IX)          # dollars a day, 10% of the account in 20 orders
        S.loc[IX.strftime('%Y-%m').isin(use)&S[f'thin{n}_{A}'].isna(),f'thin{n}_{A}']=0.
e=pd.read_csv(OUT+'events_daily.csv',index_col=0,parse_dates=True)
for C in(500,1000,1250,2000,2500,5000): S[f'ev_{C}']=e[f'usd_{C}'];S[f'held_{C}']=e[f'held_{C}']
S=S[:'2025-06-30'];S.rename_axis('date').to_csv(OUT+'series.csv',float_format='%.7f')
print(stats(S.trend_ex,S.bills),stats(S.trend_fund,S.bills),stats(S.mint,S.bills),stats(S.reserve,S.bills),'link of forms',round(S.trend_ex.corr(S.trend_fund),2));m=S.index.strftime('%Y-%m').isin(use);y=pd.Series(m,S.index)['2024-07':]
for A in(5000,10000,25000,50000,100000,250000): x=S['2024-07':];print(A,'thin points a year since July 2024',round(100*x[f'thin_{A}'].sum()/A,2),'gate shut',round(100*x[f'thin_shut_{A}'].sum()/A,2),'USDC only',round(100*x[f'thin_USDC_{A}'].sum()/A,2),'all months',round(100*S[f'thin_{A}'].sum()/A/m.sum()*365,2),'shut',round(100*S[f'thin_shut_{A}'].sum()/A/m.sum()*365,2))
print('crash C since July 2024 b, c',round(100*S.crash_b['2024-07':].sum(),2),round(100*S.crash_c['2024-07':].sum(),2),'thin months',use)
