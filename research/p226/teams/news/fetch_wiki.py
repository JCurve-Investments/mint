"""Daily Wikipedia page views of coin articles (all names an article has had), human readers, to 30 June 2025. One request at a time."""
import json, os, time, urllib.parse, urllib.request, urllib.error
O = "/tmp/e8/raw/news/wiki"; os.makedirs(O, exist_ok=True)
A = dict(BTC=["Bitcoin"], ETH=["Ethereum"], LTC=["Litecoin"], XRP=["Ripple_(payment_protocol)", "XRP_Ledger", "Ripple_Labs"], DOGE=["Dogecoin"], XMR=["Monero", "Monero_(cryptocurrency)"], ADA=["Cardano_(blockchain_platform)", "Cardano_(cryptocurrency_platform)", "Cardano_(platform)"], BNB=["Binance"], TRX=["Tron_(blockchain)", "Tron_(cryptocurrency)", "TRON_(cryptocurrency)"], XLM=["Stellar_(payment_network)"], EOS=["EOS.IO"], DASH=["Dash_(cryptocurrency)"], ZEC=["Zcash"], BCH=["Bitcoin_Cash"], ETC=["Ethereum_Classic"], IOTA=["IOTA_(technology)", "IOTA_(cryptocurrency)"], XTZ=["Tezos"], NEO=["Neo_(cryptocurrency)", "NEO_(cryptocurrency)"], SOL=["Solana_(blockchain_platform)", "Solana_(blockchain)"], DOT=["Polkadot_(cryptocurrency)", "Polkadot_(blockchain_platform)", "Polkadot_(blockchain)"], AVAX=["Avalanche_(blockchain_platform)", "Avalanche_(blockchain)"], SHIB=["Shiba_Inu_(cryptocurrency)"], LINK=["Chainlink_(blockchain)", "Chainlink_(blockchain_oracle)", "Chainlink"], UNI=["Uniswap"], LUNA=["Terra_(blockchain)"], ALGO=["Algorand"], FIL=["Filecoin"])
G = [("GOLD", "Gold_as_an_investment")]
for s, a in [(s, a) for s, L in A.items() for a in L] + G:
    f = f"{O}/{s}__{a.replace('/', '_')}.json"
    if os.path.exists(f): continue
    for k in range(14):
        try:
            u = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{urllib.parse.quote(a, safe='')}/daily/2015070100/2025063000"; d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script/1.0"}), timeout=60))["items"]; json.dump({x["timestamp"][:8]: x["views"] for x in d}, open(f, "w")); print(s, a, len(d), flush=True); break
        except urllib.error.HTTPError as e:
            print(s, a, e.code, flush=True)
            if e.code == 404: break
            time.sleep(int(e.headers.get("retry-after") or 15) + 6)
        except Exception as e: print(s, a, repr(e)[:60], flush=True); time.sleep(10)
    time.sleep(6)
