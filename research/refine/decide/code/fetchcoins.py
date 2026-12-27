"""Binance coins that never traded against USDT (mostly dead): daily candles against BTC (ETH if no BTC pair), monthly zips from data.binance.vision, to June 2025. Prints names and dates only."""
import json, io, zipfile, urllib.request, re, os
D = "/tmp/e8/raw/refine_decide/b"; os.makedirs(D, exist_ok=True)
S = set(json.load(open("/tmp/run/decide/binance_syms.json"))["S"]); N = "AE AGI APPC ARN BCD BCHA BCN BCPT BOT BQX BRD CDT CHAT CLOAK CMT CND COVER DGD DLT EASY EDO ENG EVX EZ FUEL GNT GO GRS GVT HEGIC HSR ICN INS LUN MDA MOD MTH NAS NAV NCASH NXS OST PHX POA POE PPT QLC QSP RCN RDN RPX SALT SKYCOIN SNGLS SNM SPARTA SUB SWRV TNB TNT TRIG VIA VIBE WABI WINGS WPR YOYO".split()
g = lambda u: urllib.request.urlopen(u, timeout=30).read()
for b in N:
    f = f"{D}/{b}.csv"; q = next((b + e for e in ("BTC", "ETH", "BNB", "BUSD") if b + e in S), None)
    if os.path.exists(f) or not q: continue
    x = g(f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix=data/spot/monthly/klines/{q}/1d/").decode(); K = sorted(k for k in re.findall(r"<Key>([^<]+\.zip)</Key>", x) if k[-11:-4] <= "2025-06"); R = []
    for k in K:
        try: z = zipfile.ZipFile(io.BytesIO(g("https://data.binance.vision/" + k))); R += [q + "," + l for l in z.read(z.namelist()[0]).decode().split("\n") if l and l[0].isdigit()]
        except Exception as e: print(k, type(e).__name__)
    open(f, "w").write("\n".join(R)); print(q, len(R), end="; ", flush=True)
