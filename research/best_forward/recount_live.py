"""Independent recount of the logged Bitcoin live decisions, straight from Coinbase; does not use live.py.
usage: recount_live.py <decisions.csv>"""
import csv,sys,json,urllib.request,math,datetime as dt
U=dt.timezone.utc
def get(a,z): return json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=21600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={z:%Y-%m-%dT%H:%M:%SZ}",headers={"User-Agent":"Mozilla/5.0"})).read())
for r in csv.DictReader(open(sys.argv[1])):
    if r['book']=='gold': continue
    t=dt.datetime.fromisoformat(r['decision_utc'].replace('Z','+00:00')); P={}; z=t
    for _ in range(5):
        a=z-dt.timedelta(hours=6*298)
        for x in get(a,z-dt.timedelta(hours=6)): P[dt.datetime.fromtimestamp(x[0],U)+dt.timedelta(hours=6)]=x[4]
        z=a
    p=[P[k] for k in sorted(P) if k.hour==t.hour]; v=None
    for a,b in zip(p,p[1:]): q=(b/a-1)**2; v=q if v is None else v*2**-.05+q*(1-2**-.05)
    m=p[-1]/p[-31]-1; w=min((m>0)*min(.4/math.sqrt(v*365),1),.85)
    print(r['decision_utc'],r['model'],r['book'],'| logged price',r['price'],'mine',p[-1],'| 30-day move %.1f%%'%(100*m),'signal',r['signal'],int(m>0),'| vol',r['volatility'],round(math.sqrt(v),6),'| hold',r['held_weight'],w,'| logged',r['logged_utc'][11:19])
