"""RECOVERY-1 downloads: other coins, as fresh data for frozen recipes. usage: fetch2.py <raw folder> coins|kraken|eth_options. Nothing on or after 2025-07-01 is requested."""
import os, sys
WANT = sys.argv[2]; RAW = sys.argv[1]; sys.argv = ["fetch.py", RAW, "none"]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "eight"))
import fetch as X
from fetch import *
COINS = "ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT".split()


def coins():
    def one(a):
        c, p = a; d = f"{RAW}/coins/{c}"; os.makedirs(d, exist_ok=True); f = f"{d}/{c}USDT-1h-{p}.zip"
        if not os.path.exists(f):
            b = get(f"{BV}spot/monthly/klines/{c}USDT/1h/{c}USDT-1h-{p}.zip")
            if b: open(f, "wb").write(b)
    J = [(c, p) for c in COINS for p in pd.period_range("2019-01" if c == "ETH" else "2022-01", "2025-06", freq="M")]
    with ThreadPoolExecutor(16) as ex: list(ex.map(one, J))
    print("coins", len(J))


def kraken2():
    def one(c):
        L = []; t = pd.Timestamp("2022-03-01")
        while t < END:
            e = min(t + pd.Timedelta(days=60), END); r = json.loads(get(f"https://futures.kraken.com/api/charts/v1/analytics/PF_{c}USD/liquidation-volume?since={int(t.timestamp())}&to={int(e.timestamp()) - 1}&interval=3600", miss=b'{"result":{"timestamp":[],"data":[]}}')).get("result") or {"timestamp": [], "data": []}; L += [(c, a, float(b)) for a, b in zip(r["timestamp"], r["data"])]; t = e
        return L
    with ThreadPoolExecutor(5) as ex: L = [x for r in ex.map(one, COINS) for x in r]
    d = pd.DataFrame(L, columns=["coin", "t", "v"]).drop_duplicates(["coin", "t"]); d.to_csv(f"{RAW}/kraken_coins.csv", index=False); print(d.groupby("coin").agg(n=("t", "size"), first=("t", "min"), nonzero=("v", lambda v: (v > 0).mean())))


def eth_options():
    """At-the-money call and put at the 2 nearest strikes, expiry nearest 25 days (10 to 60), as for Bitcoin."""
    while not os.path.exists(f"{RAW}/coins/ETH/ETHUSDT-1h-2025-06.zip"): time.sleep(2)
    S = {}
    for f in sorted(os.listdir(f"{RAW}/coins/ETH")):
        a = rows(open(f"{RAW}/coins/ETH/{f}", "rb").read()); a = a[a[0].str.isdigit()]
        for t, c in zip(a[0].astype("int64"), a[4].astype(float)): S[t // 1000 if t > 1e14 else t] = c
    r = json.loads(get("https://history.deribit.com/api/v2/public/get_instruments?currency=ETH&kind=option&expired=true&include_old=true&count=10000"))["result"]
    I = pd.DataFrame([(x["instrument_name"], x["expiration_timestamp"], x["creation_timestamp"], x["strike"], x["option_type"][0].upper()) for x in r if x["expiration_timestamp"] < ENDMS + 60 * 864e5], columns=["name", "exp", "cr", "K", "cp"]).drop_duplicates("name").sort_values("exp"); jobs = []
    for d in pd.date_range("2019-06-01", "2025-07-01"):
        t = int(d.timestamp() * 1000); s = S.get(t - 3600000)
        if not s: continue
        J = I[(I.cr < t - 864e5) & (I.exp > t + 10 * 864e5) & (I.exp < t + 60 * 864e5)]; n = J.groupby("exp").size(); n = n[n >= 12]
        if n.empty: continue
        e = min(n.index, key=lambda x: abs(x - t - 25 * 864e5)); J = J[J.exp == e]; ks = sorted(J.K.unique(), key=lambda k: abs(k / s - 1))[:2]; jobs += [(str(d.date()), t, x) for x in J[J.K.isin(ks)].name]
    print("requests", len(jobs), flush=True)
    def one(j):
        d, t, n = j; r = json.loads(get(f"{DB}get_tradingview_chart_data?instrument_name={n}&start_timestamp={t - 86400000}&end_timestamp={t - 1}&resolution=60"))["result"]; return json.dumps([d, n, [(a, c, v) for a, c, v in zip(r["ticks"], r["close"], r["volume"]) if v > 0 and a < t]])
    with ThreadPoolExecutor(12) as ex: L = list(ex.map(one, jobs))
    open(f"{RAW}/eth_atm.jsonl", "w").write("\n".join(L)); print("done", len(L))


{"coins": coins, "kraken": kraken2, "eth_options": eth_options}[WANT]()
