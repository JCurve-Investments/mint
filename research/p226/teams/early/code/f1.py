"""P226 early downloads. Every request ends 30 Jun 2025."""
import io,json,os,re,sys,time,csv,urllib.parse,urllib.request,zipfile,urllib.error
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
R="/tmp/e8/raw/early"; os.makedirs(R,exist_ok=True)
def get(u,ua=True,t=60,n=4):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"} if ua else {}),timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code==404: raise
            err=e; time.sleep(2**k)
        except Exception as e: err=e; time.sleep(2**k)
    raise err
def cm():
    L=[]
    for a in "btc ltc bch doge etc dash zec eth xmr dcr".split():
        for y0,y1 in (("2010-07-18","2018-06-30"),("2018-07-01","2025-06-30")):
            try:
                u=f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={a}&metrics=HashRate,AdrActCnt,IssTotUSD,PriceUSD&start_time={y0}&end_time={y1}&page_size=10000&ignore_forbidden_errors=true&ignore_unsupported_errors=true"
                while u:
                    j=json.loads(get(u)); L+=j["data"]; u=j.get("next_page_url")
            except Exception as e: print(a,y0,repr(e)[:200])
            time.sleep(.7)
    d=pd.DataFrame(L); d["time"]=pd.to_datetime(d.time.str[:10]); d=d[d.time<"2025-07-01"]
    for c in d.columns[2:]: d[c]=pd.to_numeric(d[c])
    d.to_parquet(f"{R}/cm.parquet"); print(d.groupby("asset").time.agg(["min","max","size"]), d.columns.tolist())
def fred():
    for s in "WALCL WDTGAL RRPONTSYD DFII10 DGS2".split():
        t=get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={s}&cosd=2002-01-01&coed=2025-06-30",ua=False).decode(); open(f"{R}/{s}.csv","w").write(t); print(s,t[:40].replace("\n"," "),t[-30:].replace("\n"," "))
CODE={"GCF":"088691","SIF":"084691","HGF":"085692","CLF":"067651","HOF":"022651","NGF":"023651","ZCF":"002602","ZSF":"005602","ZWF":"001602","KCF":"083731","SBF":"080732","CTF":"033661","LEF":"057642","ZNF":"043602","ZBF":"020601","6EF":"099741","6JF":"097741","6BF":"096742","6AF":"232741","ESF":"13874A","NQF":"209742"}
def cot():
    def one(m):
        q=urllib.parse.urlencode({"$where":f"cftc_contract_market_code='{CODE[m]}' and report_date_as_yyyy_mm_dd<'2025-07-01'","$limit":5000,"$order":"report_date_as_yyyy_mm_dd","$select":"report_date_as_yyyy_mm_dd,open_interest_all,noncomm_positions_long_all,noncomm_positions_short_all,comm_positions_long_all,comm_positions_short_all"}); a=pd.DataFrame(json.loads(get(f"https://publicreporting.cftc.gov/resource/6dca-aqww.json?{q}"))); a["m"]=m; return a
    with ThreadPoolExecutor(3) as ex: a=pd.concat(ex.map(one,CODE)); a.to_parquet(f"{R}/cot.parquet"); print(a.groupby("m").report_date_as_yyyy_mm_dd.agg(["min","max","size"]))
def stable():
    j=json.loads(get("https://stablecoins.llama.fi/stablecoincharts/all")); s=pd.Series({pd.Timestamp(int(r["date"]),unit="s"):float(sum((r.get("totalCirculatingUSD") or r["totalCirculating"]).values())) for r in j if int(r["date"])<1751328000}); s.to_frame("v").to_csv(f"{R}/stable.csv"); print(len(s),s.index[0],s.index[-1],s.iloc[-1])
def yah(a):
    s,p1=a; 
    try: r=json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={p1}&period2=1751328000&interval=1d&events=div%2Csplit"))["chart"]["result"][0]
    except Exception as e: return f"{s} FAILED {repr(e)[:100]}"
    q=r["indicators"]["quote"][0]; ix=pd.to_datetime(r["timestamp"],unit="s",utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); a=pd.DataFrame(dict(o=q["open"],c=q["close"],v=q["volume"],adj=(r["indicators"].get("adjclose") or [{}])[0].get("adjclose",q["close"])),ix).dropna(subset=["c"]); a=a[~a.index.duplicated(keep="last")]; a=a[a.index<"2025-07-01"]; a.to_csv(f"{R}/y_{s.strip('^').replace('=','')}.csv"); return f"{s} {len(a)} {a.index[0].date()} {a.index[-1].date()}"
def yahoo():
    L=[(s,1420070400) for s in "ETHE ETCG LTCN BCHG GBTC GDLC ZEC-USD BCH-USD ETC-USD LTC-USD ETH-USD".split()]+[("^GSPC",-1325635200)]+[(s,0) for s in "^N225 ^HSI ^FTSE ^GDAXI ^GSPTSE ^AXJO ^FCHI ^SSMI ^STOXX50E ^BFX ^AEX".split()]+[(s,946684800) for s in "TRY=X BRL=X UAH=X ZAR=X ARS=X RUB=X EURUSD=X IGOV BWX BNDX EMB LEMB TLT IEF IEI SHY LQD AGG TIP VGIT VGLT EDV ZROZ SPY ITE".split()]
    with ThreadPoolExecutor(4) as ex: print("\n".join(ex.map(yah,L)))
def usdt():
    def one(x):
        s,m=x; u=f"https://data.binance.vision/data/spot/monthly/klines/{s}/1d/{s}-1d-{m}.zip"
        try: z=zipfile.ZipFile(io.BytesIO(get(u,True,40,2)))
        except Exception: return None
        a=pd.read_csv(z.open(z.namelist()[0]),header=None); a=a[pd.to_numeric(a[0],errors="coerce").notna()]; t=pd.to_numeric(a[0]); t=t.where(t<1e14,t/1000); return pd.DataFrame(dict(s=s,t=pd.to_datetime(t,unit="ms"),c=pd.to_numeric(a[4]),qv=pd.to_numeric(a[7])))
    jobs=[(s,str(p)) for s in ("USDTTRY","USDTBRL","USDTUAH","USDTZAR","USDTARS","USDTRUB","EURUSDT") for p in pd.period_range("2019-09","2025-06",freq="M")]
    with ThreadPoolExecutor(8) as ex: a=pd.concat([x for x in ex.map(one,jobs) if x is not None])
    a=a[a.t<"2025-07-01"]; a.to_parquet(f"{R}/usdt.parquet"); print(a.groupby("s").t.agg(["min","max","size"]))
for k in sys.argv[1:]:
    try: globals()[k]()
    except Exception as e: print(k,"FAILED",repr(e)[:300])
