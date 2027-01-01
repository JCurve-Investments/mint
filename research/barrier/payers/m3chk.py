import pandas as pd,numpy as np
exec(open('m3b.py').read().split("E=dict")[0])
i=d.index.tz_localize('Europe/Athens',ambiguous='NaT',nonexistent='NaT').tz_convert('America/New_York'); k=(i.hour==16)&(i.minute==0); s4=pd.Series(d.Open.values[k],i[k].normalize().tz_localize(None)).groupby(level=0).first()
q=100*np.log(s4/(A.GLD*10)).dropna(); m=q.groupby(q.index.to_period('M')).median(); print('spot file over GLD x10, %: change a year (should be +.40)',m.groupby(m.index.year).last().diff().round(2).to_dict()); print(m['2017':'2019'].round(2).to_dict())
b=100*np.log(A['GC=F']/S).dropna(); z=b['2018']; print(z.groupby([z.index.month,z.index.day//6]).median().unstack().round(2).to_string())
v=Y[Y.s=='GC=F'].v; print(v['2018-03':'2018-05'].tolist())
