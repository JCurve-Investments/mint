"""Missing headline pages, Jan 2024 on, one at a time, stops at the last page before 25 June 2025. Same public viewer as NEWS-1. usage: fetch_cd.py"""
import html, json, os, time, urllib.request, urllib.error
import pandas as pd
U = "https://huggingface.co/datasets/maryamfakhari/crypto-news-coindesk-2020-2025/viewer/default/train?p=%d"; K = '"sampleData":{"columns"'; D = "/tmp/e8/raw/news/cd"
a = pd.read_parquet('/mnt/project-files/news_test/news_cd.parquet', columns=['page']); b = pd.read_parquet('/mnt/project-files/news_test/news_cd_part2.parquet', columns=['page']); have = set(a.page) | set(b.page)
def get(p):
    for k in range(6):
        try:
            s = html.unescape(urllib.request.urlopen(U % p, timeout=60).read().decode("utf8")); r = json.JSONDecoder(strict=False).raw_decode(s[s.index(K) + 13:])[0]["rows"]; return [[x["cells"][c].get("value") for c in ("published_on", "title", "source")] for x in r]
        except urllib.error.HTTPError as e: print(p, e.code, flush=True); time.sleep(60 if e.code == 429 else 3 * 2 ** k)
        except Exception as e: print(p, repr(e)[:100], flush=True); time.sleep(3)
for p in range(1000, 6000):
    f = f"{D}/{p}.json"
    if p in have or os.path.exists(f): continue
    r = get(p)
    if r is None: continue
    t = max(str(x[0]) for x in r if x[0]) if r else "9"
    r = [x for x in r if x[0] and str(x[0]) < "2025-07-01"]
    json.dump(r, open(f + ".p", "w")); os.replace(f + ".p", f)
    if p % 20 == 0: print(p, len(r), t, flush=True)
    if t >= "2025-06-25": print("stop", p, t); break
    time.sleep(2.6)
print("done", flush=True)
