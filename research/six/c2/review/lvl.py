from my import *
for s in ['udxusd','etxeur','grxeur','frxeur','spxusd','ukxgbp','usdtry','wtiusd','bcousd']:
    d=raw(s).set_index('ts'); q=d.close.resample('D').last().dropna(); j=np.log(q).diff(); print(s,q.index[0].date(),q.index[-1].date(),'jumps',[(str(a.date()),round(q.shift()[a],1),round(q[a],1)) for a in j[j.abs()>.12].index][:12])
