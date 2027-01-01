# cut on arrival: keep rows before July 2025, print only text and shape
import pandas as pd,io,subprocess
b=subprocess.run(['curl','-sL','-m','40','https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/Time-Series-Momentum-Factors-Monthly.xlsx'],capture_output=True).stdout
S=pd.read_excel(io.BytesIO(b),header=None,sheet_name=None)
for k,x in S.items():
    t=x[x[0].map(lambda v:isinstance(v,str))|x[0].isna()]; print('##',k,x.shape); print(t.head(20).to_string(max_colwidth=160)[:3500])
    dt=pd.to_datetime(x[0],errors='coerce') if x.shape[1]>3 else None
    if dt is not None and dt.notna().sum()>200:
        z=x[dt.notna()&(dt<'2025-07-01')]; h=x.loc[z.index[0]-1]; z=z.copy(); z.columns=['date']+[str(q) for q in h[1:]]; z.to_csv('raw/aqr.csv',index=False); print('KEPT',len(z),z.date.iloc[0],z.date.iloc[-1],list(z.columns))
