"""One try per venue: how far back do public minute bars, trades and books answer without login? (reachability only; prices are not kept)"""
import json,time,urllib.request
def q(u,body=None):
    try:
        r=urllib.request.Request(u,data=json.dumps(body).encode() if body else None,headers={'User-Agent':'python','Content-Type':'application/json'});return json.loads(urllib.request.urlopen(r,timeout=25).read())
    except Exception as e: return 'FAULT '+repr(e)[:80]
now=int(time.time());iso=lambda t:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t));O={}
cb='https://api.exchange.coinbase.com'
p=q(cb+'/products');O['coinbase USD pairs online']=len([x for x in p if x['quote_currency']=='USD' and x['status']=='online' and not x['trading_disabled']])
c=q(cb+f'/products/SOL-USD/candles?granularity=60&start={iso(now-86400*400)}&end={iso(now-86400*400+600)}');O['coinbase 1m bars 400 days back']=len(c)
t=q(cb+'/products/SOL-USD/trades?limit=1000');O['coinbase trades page']=len(t);O['coinbase page span s']=t[0]['time']+' '+t[-1]['time'];x=q(cb+f"/products/SOL-USD/trades?limit=1000&after={t[0]['trade_id']-3000000}");O['coinbase trades 3m ids back']=(len(x),x[0]['time'] if isinstance(x,list) and x else x)
b=q(cb+'/products/SOL-USD/book?level=2');O['coinbase book levels']=(len(b['bids']),len(b['asks']));O['coinbase book depth % below']=100*(1-float(b['bids'][-1][0])/float(b['bids'][0][0]));O['coinbase stats']=list(q(cb+'/products/stats').items())[0] if 1 else 0
O['coinbase stats']=str(O['coinbase stats'])[:0]+'all-pair 24h stats answer'
k=q('https://api.kraken.com/0/public/OHLC?pair=SOLUSD&interval=1');O['kraken 1m bars']=[len(v) for a,v in k['result'].items() if a!='last'];k=q(f'https://api.kraken.com/0/public/Trades?pair=SOLUSD&since={now-86400*400}&count=1000');O['kraken trades 400 days back']=[(len(v),iso(v[0][2])) for a,v in k['result'].items() if a!='last'];k=q('https://api.kraken.com/0/public/Depth?pair=SOLUSD&count=500');O['kraken book']=[(len(v['bids']),100*(1-float(v['bids'][-1][0])/float(v['bids'][0][0]))) for v in k['result'].values()];k=q('https://api.kraken.com/0/public/AssetPairs');O['kraken USD pairs']=len([1 for v in k['result'].values() if v.get('quote')=='ZUSD'])
h='https://api.hyperliquid.xyz/info';x=q(h,dict(type='candleSnapshot',req=dict(coin='SOL',interval='1m',startTime=(now-86400*30)*1000,endTime=now*1000)));O['hyperliquid 1m bars']=(len(x),iso(x[0]['t']/1000));x=q(h,dict(type='recentTrades',coin='SOL'));O['hyperliquid trades']=(len(x),(x[0]['time']-x[-1]['time'])/1000);x=q(h,dict(type='l2Book',coin='SOL'));O['hyperliquid book']=(len(x['levels'][0]),100*(1-float(x['levels'][0][-1]['px'])/float(x['levels'][0][0]['px'])));x=q(h,dict(type='l2Book',coin='SOL',nSigFigs=2));O['hyperliquid book coarse 2 digits']=(len(x['levels'][0]),100*(1-float(x['levels'][0][-1]['px'])/float(x['levels'][0][0]['px'])))
O['refused by this machine (one try each, not repeated)']=['api.kucoin.com 403','www.okx.com 403','www.bitstamp.net 403']
json.dump(O,open('/home/user/w/r/research/grand3/crash/out/venues.json','w'),indent=1,default=str);print(json.dumps(O,indent=1,default=str))
