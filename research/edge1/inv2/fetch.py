"""EDGE-1 inv2 downloads. Every request ends 30 June 2025. usage: python -I fetch.py cm|cot|rates|eia"""
import io, json, os, sys, time, urllib.parse, urllib.request
import pandas as pd
O = "/tmp/e8/raw/e1/inv2"; os.makedirs(O, exist_ok=True); L = "2025-06-30"
def get(u, n=3):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()
        except Exception as e: err = e; time.sleep(3 * 2 ** k)
    print("FAILED", u[:110], err, flush=True)
def put(d, f): d.to_parquet(f + ".tmp"); os.rename(f + ".tmp", f)
def cm():
    P = pd.read_parquet("/tmp/e8/raw/t3/pool.parquet"); C = {m.split("USDT")[0].lower() for m in P[P.kind == "coin"].m} | {"btc"}
    c = json.loads(get("https://community-api.coinmetrics.io/v4/catalog-v2/asset-metrics?metrics=CapMVRVCur&page_size=1000"))["data"]; A = {}
    for a in c:
        b = a["asset"].split("_")[0].replace("avaxc", "avax")
        if b in C and b not in ("busd", "usdc", "pax", "wbtc", "paxg"): A[a["asset"]] = b
    R = []
    for a, b in A.items():
        for ms in (["CapMVRVCur", "AdrActCnt"] + (["HashRate"] if a == "btc" else []),):
            u = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={a}&metrics={','.join(ms)}&frequency=1d&start_time=2010-01-01&end_time={L}&page_size=10000&ignore_unsupported_errors=true"
            while u:
                r = get(u); r = json.loads(r) if r else {}; R += [dict(coin=b, src=a, **x) for x in r.get("data", [])]; u = r.get("next_page_url"); time.sleep(.7)
    d = pd.DataFrame(R); d["d"] = pd.to_datetime(d.time.str[:10]); d = d[d.d <= L]
    for m in ("CapMVRVCur", "AdrActCnt", "HashRate"): d[m] = pd.to_numeric(d[m], errors="coerce")
    put(d.drop(columns=["time", "asset"]), f"{O}/cm.parquet"); print(d.groupby("coin").agg(a=("d", "min"), b=("d", "max"), mv=("CapMVRVCur", "count"), ad=("AdrActCnt", "count")).to_string())
COT = {"001602": "ZWF", "002602": "ZCF", "005602": "ZSF", "033661": "CTF", "080732": "SBF", "083731": "KCF", "057642": "LEF", "067651": "CLF", "023651": "NGF", "022651": "HOF", "084691": "SIF", "085692": "HGF", "088691": "GCF", "099741": "6EF", "097741": "6JF", "096742": "6BF", "232741": "6AF", "090741": "6CF", "098662": "DX", "043602": "ZNF", "020601": "ZBF", "13874A": "ESF", "209742": "NQF", "239742": "RTY", "23977A": "RTYold", "244041": "EAFE", "244042": "EM", "240741": "NKD"}
def cot():
    F = "report_date_as_yyyy_mm_dd,open_interest_all,traders_tot_all,traders_noncomm_long_all,traders_noncomm_short_all,conc_net_le_4_tdr_long_all,conc_net_le_4_tdr_short_all"; R = []
    for c, m in COT.items():
        u = "https://publicreporting.cftc.gov/resource/6dca-aqww.json?" + urllib.parse.urlencode({"$select": F, "$where": f"cftc_contract_market_code='{c}' AND report_date_as_yyyy_mm_dd<='{L}'", "$limit": 5000, "$order": "report_date_as_yyyy_mm_dd"}); r = json.loads(get(u) or b"[]"); print(m, len(r), r[0]["report_date_as_yyyy_mm_dd"][:10] if r else "", r[-1]["report_date_as_yyyy_mm_dd"][:10] if r else "", flush=True); R += [dict(m=m, **x) for x in r]
    d = pd.DataFrame(R); d["d"] = pd.to_datetime(d.pop("report_date_as_yyyy_mm_dd").str[:10])
    for c in d.columns.difference(["m", "d"]): d[c] = pd.to_numeric(d[c], errors="coerce")
    put(d, f"{O}/cot.parquet")
def rates():
    for i in "WALCL WTREGEN RRPONTSYD DGS3MO DGS2 DGS10 DGS30 IR3TIB01EZM156N IR3TIB01GBM156N IR3TIB01JPM156N IR3TIB01AUM156N IR3TIB01CAM156N IR3TIB01DEM156N".split():
        b = get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={i}&vintage_date={L}")
        if b is None: continue
        d = pd.read_csv(io.BytesIO(b)); d.columns = ["d", "v"]; d["d"] = pd.to_datetime(d.d); d["v"] = pd.to_numeric(d.v, errors="coerce"); d = d[d.d <= L].dropna(); put(d, f"{O}/{i}.parquet"); print(i, len(d), d.d.min().date(), d.d.max().date(), d.v.iloc[-1], flush=True)
def eia():
    for i in "RCLC1 RCLC4 RNGC1 RNGC4 EER_EPD2F_PE1_Y35NY_DPG EER_EPD2F_PE4_Y35NY_DPG".split():
        b = get(f"https://www.eia.gov/dnav/pet/hist_xls/{i}d.xls" if i[1] != "N" else f"https://www.eia.gov/dnav/ng/hist_xls/{i}d.xls", 1); print(i, None if b is None else (len(b), b[:4]), flush=True)
        if b: open(f"{O}/{i}.xls", "wb").write(b)
globals()[sys.argv[1]]()
