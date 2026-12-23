"""Daily Wikipedia page views to 30 June 2025, one request at a time."""
import json, os, time, urllib.request, urllib.parse
O = "/tmp/e8/raw/e1/wiki"; J = [("en", "Bitcoin"), ("en", "Gold_as_an_investment"), ("en", "Gold"), ("de", "Bitcoin"), ("es", "Bitcoin"), ("fr", "Bitcoin"), ("ru", "Биткойн"), ("ja", "ビットコイン")]
for l, a in J:
    f = f"{O}/{l}_{'Bitcoin' if l != 'en' else a}.json"
    if os.path.exists(f): continue
    for k in range(5):
        try:
            u = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{l}.wikipedia/all-access/user/{urllib.parse.quote(a, safe='')}/daily/2015070100/2025063000"
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script/1.0"}), timeout=60))["items"]; json.dump({x["timestamp"][:8]: x["views"] for x in d}, open(f + ".tmp", "w")); os.rename(f + ".tmp", f); print(l, a, len(d), d[0]["timestamp"], d[-1]["timestamp"], flush=True); break
        except Exception as e: print(l, a, str(e)[:100], flush=True); time.sleep(20 * (k + 1))
    time.sleep(2)
