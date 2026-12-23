"""CoinDesk headline pages (public dataset viewer; 100 pages per 5 minutes) covering the 24 h before each buy. Time, title, source only.
usage: fetch_cd.py <pages.json> <cache dir>"""
import html, json, os, sys, time, urllib.request, urllib.error
U = "https://huggingface.co/datasets/maryamfakhari/crypto-news-coindesk-2020-2025/viewer/default/train?p=%d"; K = '"sampleData":{"columns"'; P = json.load(open(sys.argv[1])); D = sys.argv[2]; os.makedirs(D, exist_ok=True)
for p in P:
    f = f"{D}/{p}.json"
    if os.path.exists(f): continue
    for k in range(6):
        t = time.time()
        try:
            s = html.unescape(urllib.request.urlopen(U % p, timeout=60).read().decode("utf8")); r = json.JSONDecoder(strict=False).raw_decode(s[s.index(K) + 13:])[0]["rows"]
            json.dump([[x["cells"][c].get("value") for c in ("published_on", "title", "source")] for x in r], open(f + ".p", "w")); os.replace(f + ".p", f); time.sleep(max(0, 3.05 - time.time() + t)); break
        except urllib.error.HTTPError as e: print(p, e.code, flush=True); time.sleep(60 if e.code == 429 else 3 * 2 ** k)
        except Exception as e: print(p, repr(e)[:100], flush=True); time.sleep(3)
print("done", flush=True)
