# structure only: which minutes exist, and when the market's own clock is busiest; NO signed returns
import fixed,hd,pandas as pd,numpy as np
Z={'jpxjpy':'Asia/Tokyo','hkxhkd':'Asia/Hong_Kong','grxeur':'Europe/Berlin','frxeur':'Europe/Berlin','etxeur':'Europe/Berlin','ukxgbp':'Europe/London'}
for m,z in Z.items():
    x=fixed.load(m); i=x.index.tz_localize('UTC').tz_convert(z); k=i.hour*2+i.minute//30; dd=pd.Series(i.date).nunique(); print('\n',m,z,x.index[0],x.index[-1],'days',dd)
    for a,b in((2010,2012),(2013,2016),(2017,2018),(2019,2022),(2023,2025)):
        w=(i.year>=a)&(i.year<=b)
        if w.sum()==0: continue
        n=pd.Series(i[w].date).nunique(); c=pd.Series(k[w]).value_counts().sort_index(); r=(1e4*np.log(x.h/x.l))[w]; print(a,b,n,'fill%',{f'{h//2}:{30*(h%2):02d}':round(v/n/30*100) for h,v in c.items()})
        q=r.groupby(k[w]).mean(); print('    range bp',{f'{h//2}:{30*(h%2):02d}':round(v,1) for h,v in q.items()})
