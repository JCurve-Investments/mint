"""M3: who pays to hold gold with borrowed money? Implied rate = ln(future/spot)/T, both at 13:30 New York, less the Treasury yield of the same length."""
import json,numpy as np,pandas as pd
d=pd.read_json('/tmp/payers/hf/x15.jsonl',lines=True); d['t']=pd.to_datetime(d.Date,format='%Y.%m.%d %H:%M'); d=d[d.t<'2025-07-01'].set_index('t'); Y=pd.read_parquet('/tmp/payers/yh.parquet'); A=Y.pivot_table(index=Y.index,columns='s',values='c')
def spot(tz):
    i=d.index.tz_localize('Etc/GMT'+tz if tz[0] in '+-' else tz,ambiguous='NaT',nonexistent='NaT').tz_convert('America/New_York'); k=(i.hour==13)&(i.minute==30); return pd.Series(d.Open.values[k],i[k].normalize().tz_localize(None)).groupby(level=0).first()
if __name__=='__main__':
    for tz in('UTC','Europe/Athens','-3','America/New_York'):
        s=spot(tz); r=np.log(s).diff(); g=np.log(A['GC=F']).diff(); z=pd.concat([r,g],axis=1).dropna(); print(tz,len(s),{y:round(float(q.corr().iloc[0,1]),3) for y,q in z.groupby(z.index.year) if y in(2010,2013,2016,2019,2022,2024)})
