import requests,time,numpy as np
for i in (1000000,10000000,50000000,100000000,300000000,500000000,800000000):
    time.sleep(.6);j=requests.get(f'https://api.exchange.coinbase.com/products/BTC-USD/trades?limit=1000&after={i}').json()
    assert j[0]['time']<'2025-07-01';j=j[::-1];p=np.array([float(x['price']) for x in j]);s=np.array([1 if x['side']=='sell' else -1 for x in j]);d=np.diff(p);m=d!=0
    print(j[0]['time'][:10],'print with its tick: same side',round((np.sign(d[m])==s[1:][m]).mean(),2),'page move',round(p[-1]/p[0]-1,4),'net',s.mean().round(2))
