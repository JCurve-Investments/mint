"""Real markets for exam E3 (Yahoo daily closes). Nothing dated 2025-07-01 or later is requested or kept."""
import json, os, sys, time, urllib.request, urllib.parse
import pandas as pd
OUT = os.environ.get("RDATA", "/home/user/rdata"); os.makedirs(OUT, exist_ok=True)
G1 = {"BTC": "BTC-USD", "ETH": "ETH-USD", "LTC": "LTC-USD", "XRP": "XRP-USD", "BNB": "BNB-USD", "ADA": "ADA-USD", "DOGE": "DOGE-USD", "SOL": "SOL-USD"}
G2 = {"Gold": "GC=F", "Silver": "SI=F", "Platinum": "PL=F", "Copper": "HG=F", "Brent oil": "BZ=F", "Natural gas": "NG=F", "Corn": "ZC=F", "Wheat": "ZW=F",
      "Soybeans": "ZS=F", "Coffee": "KC=F", "Cotton": "CT=F", "Sugar": "SB=F", "S&P 500": "^GSPC", "Nikkei": "^N225", "DAX": "^GDAXI", "EURUSD": "EURUSD=X",
      "GBPUSD": "GBPUSD=X", "USDJPY": "JPY=X", "US bonds (TLT)": "TLT"}
if __name__ == "__main__":
    for nm, s in (G1 | G2).items():
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=946684800&period2=1751241600&interval=1d"
        for k in range(5):
            try: j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())["chart"]["result"][0]; break
            except Exception as e: print("retry", nm, e, file=sys.stderr); time.sleep(3 * 2 ** k)
        q = j["indicators"]; c = q["adjclose"][0]["adjclose"] if s == "TLT" else q["quote"][0]["close"]
        d = pd.DataFrame({"date": pd.to_datetime(j["timestamp"], unit="s").normalize(), "c": c}).dropna()
        d = d[d.date < "2025-07-01"].drop_duplicates("date", keep="last"); d.to_csv(f"{OUT}/{nm}.csv", index=False)
        r = d.c.pct_change(); print(nm, len(d), d.date.min().date(), d.date.max().date(), "min price", round(d.c.min(), 4), "largest day", round(r.abs().max(), 2)); time.sleep(1)
