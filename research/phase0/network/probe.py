"""Phase 0: reachability and history probe of the free sources AP approved (21 Dec 2026). Prints JSON; stores nothing."""
import json, subprocess, datetime as d
def get(u, ua=True):
    a=["curl","-s","-m","40","-w","\n%{http_code}",u]
    if ua: a[1:1]=["-A","Mozilla/5.0"]
    t=subprocess.run(a,capture_output=True).stdout.decode("utf-8","replace")
    body,code=t.rsplit("\n",1); return code,body
D=lambda ms: d.datetime.fromtimestamp(int(ms)/1000,d.timezone.utc).strftime("%Y-%m-%d %H:%M")
def j(u):
    c,b=get(u)
    try: return c,json.loads(b)
    except Exception: return c,b[:200]
out={}
# Deribit DVOL latest + ETH
c,x=j("https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&start_timestamp=1765000000000&end_timestamp=1798761600000&resolution=1D"); out["deribit_btc_latest"]=(c,D(x["result"]["data"][-1][0]))
c,x=j("https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=ETH&start_timestamp=1546300800000&end_timestamp=1640995200000&resolution=1D"); out["deribit_eth_first"]=(c,D(x["result"]["data"][0][0]))
c,x=j("https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&start_timestamp=1616544000000&end_timestamp=1617148800000&resolution=3600"); out["deribit_btc_hourly_first"]=(c,len(x["result"]["data"]),D(x["result"]["data"][0][0]))
# Binance funding earliest/latest
c,x=j("https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&startTime=1546300800000&limit=3"); out["binance_funding_first"]=(c,[D(r["fundingTime"]) for r in x] if isinstance(x,list) else x)
c,x=j("https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1"); out["binance_funding_latest"]=(c,x)
c,x=j("https://fapi.binance.com/futures/data/openInterestHist?symbol=BTCUSDT&period=1d&limit=500"); out["binance_oi_hist_api"]=(c,(len(x),D(x[0]["timestamp"]),D(x[-1]["timestamp"])) if isinstance(x,list) else x)
c,x=j("https://fapi.binance.com/futures/data/openInterestHist?symbol=BTCUSDT&period=1d&startTime=1577836800000&limit=5"); out["binance_oi_hist_2020"]=(c,x if not isinstance(x,list) else len(x))
c,x=j("https://fapi.binance.com/fapi/v1/premiumIndexKlines?symbol=BTCUSDT&interval=1d&startTime=1546300800000&limit=2"); out["binance_premium_klines_first"]=(c,[D(r[0]) for r in x] if isinstance(x,list) else x)
# Binance Vision bulk metrics (OI) earliest
for day in ("2020-09-01","2021-12-01","2022-01-01"):
    c,b=get(f"https://data.binance.vision/data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{day}.zip"); out["vision_metrics_"+day]=(c,len(b))
c,b=get("https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-2019-09.zip"); out["vision_funding_2019-09"]=(c,len(b))
# Bybit
c,x=j("https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&startTime=1546300800000&endTime=1609459200000&limit=200"); 
L=x["result"]["list"] if isinstance(x,dict) and x.get("result") else x; out["bybit_funding_to2021"]=(c,(len(L),D(L[-1]["fundingRateTimestamp"]),D(L[0]["fundingRateTimestamp"])) if isinstance(L,list) and L else str(x)[:200])
c,x=j("https://api.bybit.com/v5/market/funding/history?category=inverse&symbol=BTCUSD&startTime=1538352000000&endTime=1546300800000&limit=200")
L=x["result"]["list"] if isinstance(x,dict) and x.get("result") else x; out["bybit_inverse_funding_2018"]=(c,(len(L),D(L[-1]["fundingRateTimestamp"]),D(L[0]["fundingRateTimestamp"])) if isinstance(L,list) and L else str(x)[:200])
c,x=j("https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=1d&startTime=1546300800000&endTime=1609459200000&limit=200")
L=x["result"]["list"] if isinstance(x,dict) and x.get("result") else x; out["bybit_oi_to2021"]=(c,(len(L),D(L[-1]["timestamp"]),D(L[0]["timestamp"])) if isinstance(L,list) and L else str(x)[:200])
c,x=j("https://api.bybit.com/v5/market/open-interest?category=inverse&symbol=BTCUSD&intervalTime=1d&startTime=1546300800000&endTime=1609459200000&limit=200")
L=x["result"]["list"] if isinstance(x,dict) and x.get("result") else x; out["bybit_inv_oi_to2021"]=(c,(len(L),D(L[-1]["timestamp"]),D(L[0]["timestamp"])) if isinstance(L,list) and L else str(x)[:200])
print(json.dumps(out,indent=1))
