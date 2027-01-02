import requests,time,json
S=requests.Session(); t=1364774400000; E=1751324399999; o=open('/tmp/who/bfx/h.csv','w'); o.write('t,o,c,h,l,v\n'); last=0
while t<E:
    for k in range(8):
        r=S.get(f'https://api-pub.bitfinex.com/v2/candles/trade:1h:tBTCUSD/hist?limit=10000&sort=1&start={t}&end={min(E,t+9999*3600000)}',timeout=60)
        if r.status_code==200: break
        time.sleep(15)
    x=r.json(); 
    for q in x: assert q[0]<1751328000000; o.write(','.join(map(str,q))+'\n')
    t=t+10000*3600000; print(len(x),flush=True); time.sleep(7)
