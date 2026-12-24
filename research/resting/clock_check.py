import json,urllib.request,time
g=lambda u:json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research","Cache-Control":"no-cache"}),timeout=10).read())
Q=[];e=time.time()+int(__import__("sys").argv[1])
while time.time()<e:
    a=time.time()
    try:
        o=g("https://futures.kraken.com/derivatives/api/v3/orderbook?symbol=PF_XBTUSD"); b=max(x[0] for x in o["orderBook"]["bids"]); k=min(x[0] for x in o["orderBook"]["asks"]); Q.append(((a+time.time())/2,b,k))
    except Exception as x: pass
    time.sleep(max(0,.7-(time.time()-a)))
time.sleep(75); a=int(Q[0][0])//60*60; r=g(f"https://futures.kraken.com/api/charts/v1/analytics/PF_XBTUSD/orderbook?interval=60&since={a}&to={a+1200}")["result"]
json.dump([Q,r],open("/tmp/w/live.json","w"))
