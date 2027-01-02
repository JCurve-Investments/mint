"""What was paid for 30-day Bitcoin options on Deribit (trades, Nov 2024 to June 2025) against the movement before and after"""
import glob,numpy as np,pandas as pd
P=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time'],index_col='open_time').close; d=P.resample('D').last(); r=np.log(d).diff(); back=(r**2).ewm(halflife=20).mean().shift(1)**.5*365**.5; fwd=(r[::-1].pow(2).rolling(30).mean()[::-1].shift(-1))**.5*365**.5
R=[]
for f in sorted(glob.glob('/tmp/solve_fund/drb/trades/*.parquet')):
    day=pd.Timestamp(f[-18:-8]); 
    if day>pd.Timestamp('2025-06-30'): continue
    x=pd.read_parquet(f,columns=['timestamp','price','mark_price','iv','instrument_name','index_price','direction','amount']); s=x.instrument_name.str.split('-',expand=True); x['k']=s[2].astype(float); x['t']=s[3]; x['dte']=(pd.to_datetime(s[1],format='%d%b%y')-day).dt.days; x=x[x.dte.between(20,42)&(x.iv>5)]; x['m']=x.k/x.index_price-1
    for nm,lo,hi,t,side in(('call at price, bought',-.04,.04,'C','buy'),('call +20%, sold',.16,.25,'C','sell'),('call +15%, sold',.11,.19,'C','sell'),('put -10%, bought',-.13,-.07,'P','buy'),('call at price, sold',-.04,.04,'C','sell')):
        y=x[x.m.between(lo,hi)&(x.t==t)&(x.direction==side)]
        if len(y)>=3: R.append((day,nm,y.iv.median()/100,len(y)))
R=pd.DataFrame(R,columns=['d','n','iv','cnt']); R['back']=back.reindex(R.d).values; R['fwd']=fwd.reindex(R.d).values
R['rb']=R.iv/R.back; R['rf']=R.iv/R.fwd; print(R.groupby('n').agg(days=('iv','size'),iv=('iv','mean'),back=('back','mean'),fwd=('fwd','mean'),rb=('rb','median'),rf=('rf','median')).round(3)); R.to_csv('iv_days.csv',index=False)
