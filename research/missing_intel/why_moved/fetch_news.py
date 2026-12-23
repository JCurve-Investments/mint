#!/usr/bin/env python3
"""CoinDesk Data / CryptoCompare headline archive (Hugging Face maryamfakhari/crypto-news-coindesk-2020-2025), read from the
public dataset-viewer pages because the large-file host is not reachable here. Keeps time, title, source, categories only.
The site allows 100 pages per 5 minutes, so pages are read one at a time, every 3.2 s.
  fetch_news.py index        every 40th page (time index)
  fetch_news.py pages FILE   page numbers listed in FILE (json list)
  fetch_news.py pack         -> news_cd.parquet"""
import os, sys, html, json, time, urllib.request, urllib.error
import pandas as pd
WM = os.environ.get("WM", "/tmp/mi1/why_moved"); D = os.path.join(WM, "news", "cd"); os.makedirs(D, exist_ok=True)
U = "https://huggingface.co/datasets/maryamfakhari/crypto-news-coindesk-2020-2025/viewer/default/train?p=%d"
KEY = '"sampleData":{"columns"'

def page(p):
    f = os.path.join(D, f"{p}.json")
    if os.path.exists(f): return
    for k in range(6):
        t0 = time.time()
        try:
            s = html.unescape(urllib.request.urlopen(U % p, timeout=60).read().decode("utf8"))
            r = json.JSONDecoder(strict=False).raw_decode(s[s.index(KEY) + 13:])[0]["rows"]
            R = [[x["rowIdx"]] + [x["cells"][c].get("value") for c in ("published_on", "title", "source", "categories")] for x in r]
            json.dump(R, open(f + ".part", "w")); os.replace(f + ".part", f); time.sleep(max(0, 3.2 - time.time() + t0)); return
        except urllib.error.HTTPError as e: time.sleep(70 if e.code == 429 else 5 * 2 ** k)
        except Exception as e: print(p, repr(e)[:200], flush=True); time.sleep(5)
    print("FAILED", p, flush=True)

if sys.argv[1] == "index": [page(p) for p in range(0, 2292, 40)]
elif sys.argv[1] == "pages": [page(p) for p in json.load(open(sys.argv[2]))]
else:
    R = [r for x in os.listdir(D) if x.endswith(".json") for r in json.load(open(os.path.join(D, x)))]
    d = pd.DataFrame(R, columns=["i", "t", "title", "source", "cat"]).drop_duplicates("i").sort_values("i"); d["t"] = pd.to_datetime(d.t, utc=True)
    d["page"] = d.i // 100; d.to_parquet(os.path.join(WM, "news_cd.parquet")); print(len(d), d.t.min(), d.t.max())
