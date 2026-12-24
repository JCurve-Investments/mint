"""Gold headlines (day stamps, 2000-2019), public dataset viewer, one page at a time."""
import html, json, os, time, urllib.request, urllib.error
K = '"sampleData":{"columns"'; O = "/tmp/e8/raw/news/gold_heads.json"; R = []
for sp in ("train", "test"):
    for p in range(0, 200):
        for k in range(8):
            try:
                s = html.unescape(urllib.request.urlopen(f"https://huggingface.co/datasets/SaguaroCapital/sentiment-analysis-in-commodity-market-gold/viewer/default/{sp}?p={p}", timeout=60).read().decode("utf8")); q = json.JSONDecoder(strict=False).raw_decode(s[s.index(K) + 13:])[0]; r = q["rows"]; break
            except urllib.error.HTTPError as e: print(sp, p, e.code, flush=True); time.sleep(60 if e.code == 429 else 5); r = None
            except Exception as e: print(sp, p, repr(e)[:80], flush=True); time.sleep(5); r = None
        if not r: break
        if p == 0: print(list(r[0]["cells"]), flush=True)
        R += [{c: v.get("value") for c, v in x["cells"].items()} for x in r]; time.sleep(6)
        if len(r) < 100: break
    print(sp, p, len(R), flush=True)
json.dump(R, open(O, "w")); print("done", flush=True)
