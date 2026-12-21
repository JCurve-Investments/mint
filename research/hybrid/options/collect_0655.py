"""HYB-2 options forward collector: snapshot of every live BTC option (open interest, mark IV, bid/ask, underlying)
plus the BTC index, taken daily at ~06:55 UTC, before the 07:30-08:00 Deribit settlement window.
Saves forward/YYYY-MM-DD/deribit_HHMMZ.json.gz. The 00:07 UTC snapshot comes from research/hybrid/anticipation/collect
(branch claude/project-thread-egg5ej). Trades are not collected: history.deribit.com keeps about 2 years of them."""
import os, json, gzip, time, datetime as dt, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "forward")
B = "https://www.deribit.com/api/v2/public"


def get(url, tries=5):
    for k in range(tries):
        try:
            return json.load(urllib.request.urlopen(url, timeout=60))["result"]
        except Exception:
            time.sleep(5 * (k + 1))
    raise RuntimeError(url)


if __name__ == "__main__":
    now = dt.datetime.now(dt.timezone.utc)
    data = {"options": get(f"{B}/get_book_summary_by_currency?currency=BTC&kind=option"),
            "index": get(f"{B}/get_index_price?index_name=btc_usd")}
    d = os.path.join(ROOT, now.strftime("%Y-%m-%d")); os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, f"deribit_{now.strftime('%H%M')}Z.json.gz")
    with gzip.open(fn, "wt") as f:
        json.dump({"collected_at": now.isoformat(), "source": "deribit", "data": data}, f)
    print(fn, len(data["options"]), "options")
