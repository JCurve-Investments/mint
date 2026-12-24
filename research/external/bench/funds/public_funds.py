"""Daily worst falls of public systematic funds (Yahoo adjusted close, i.e. net of fees, dividends reinvested).
Data are cut at 30 June 2025 on load and the cut is asserted. Raw prices go to /tmp only."""
import json,os,subprocess,time,hashlib,sys
import pandas as pd, numpy as np
R='/tmp/ext/funds/yahoo'; os.makedirs(R,exist_ok=True)
F={'QMNIX':'AQR Equity Market Neutral I','QSPIX':'AQR Style Premia Alternative I','QLEIX':'AQR Long-Short Equity I','AQMIX':'AQR Managed Futures I',
'ASFYX':'AlphaSimplex Managed Futures Y','PQTIX':'PIMCO TRENDS Managed Futures I','VMNFX':'Vanguard Market Neutral',
'GATEX':'Gateway Fund A (real option-hedged stocks, compare Madoff)','BIL':'1-3 month T-bill ETF','TAIL':'Cambria Tail Risk ETF'}
rows=[];px={}
end=1751328000 # 1 Jul 2025 00:00 UTC
for t,n in F.items():
    f=f'{R}/{t}.json'
    if not os.path.exists(f):
        subprocess.run(['curl','-sS','-m','60','-A','Mozilla/5.0','-o',f,f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=0&period2={end}&interval=1d&events=div'],check=True); time.sleep(2)
    try: r=json.load(open(f))['chart']['result'][0]
    except Exception as e: print(t,'failed',open(f).read(80)); os.remove(f); continue
    s=pd.Series(r['indicators']['adjclose'][0]['adjclose'],pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna()
    s=s[s.index<'2025-07-01']; assert s.index.max()<pd.Timestamp('2025-07-01')
    if t=='GATEX': s=s['1990-12-31':]  # Yahoo misses a payout on 27 Dec 1990 (false one-day fall of 18.5%)
    px[t]=s
bil=px['BIL'].pct_change()
for t,s in px.items():
    d=s.pct_change().dropna(); m=s.resample('ME').last().pct_change().dropna()
    y=s.resample('YE').last().pct_change().dropna(); g=(s.iloc[-1]/s.iloc[0])**(365.25/(s.index[-1]-s.index[0]).days)-1
    dd=s/s.cummax()-1; ms=s.resample('ME').last(); mdd=(ms/ms.cummax()-1).min()
    e=(d-bil.reindex(d.index)).dropna()
    full=y.iloc[:-1] # drop part-year 2025
    w=s['2020-12-31':]; roll=(s/s.shift(756)-1).dropna()
    rows.append(dict(ticker=t,fund=F[t],start=s.index[0].date(),end=s.index[-1].date(),days=len(s),cagr_pct=100*g,vol_pct=100*d.std()*252**.5,
      sharpe_over_bills=np.nan if t=='BIL' else e.mean()/e.std()*252**.5,worst_fall_daily_pct=100*dd.min(),trough=dd.idxmin().date(),worst_fall_monthly_pct=100*mdd,
      worst_day_pct=100*d.min(),best_full_year_pct=100*full.max(),worst_full_year_pct=100*full.min(),best_3y_cagr_pct=100*((1+roll.max())**(1/3)-1) if len(roll) else np.nan,since2021_cagr_pct=100*((w.iloc[-1]/w.iloc[0])**(365.25/(w.index[-1]-w.index[0]).days)-1),since2021_worst_fall_daily_pct=100*(w/w.cummax()-1).min(),full_years_ge_30=int((full>=.3).sum()),max_abs_day=100*d.abs().max(),sha=hashlib.sha256(open(f'{R}/{t}.json','rb').read()).hexdigest()[:12]))
o=pd.DataFrame(rows).round(2); o.to_csv(sys.argv[1],index=False); print(o.drop(columns=['fund','sha']).to_string())
