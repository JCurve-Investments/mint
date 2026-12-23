"""CONF-1 part E: paper-only fast watcher. Public data in, log lines out: no account, key or order.
One live exchange stream (Deribit; Kraken Futures by request as a fallback) and all news feeds read at the same time. A new story is sorted by fixed rules in microseconds,
a sudden price move raises an alarm at once, and the share of the move already done is written down for both.
usage: watcher.py <minutes> <output folder>"""
import asyncio, email.utils, html, json, math, os, re, ssl, statistics as stt, sys, time, urllib.request, xml.etree.ElementTree as ET
from collections import deque
import websockets
MIN, OUT = float(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True); START = time.time(); UA = {"User-Agent": "Mozilla/5.0 (paper research watcher)"}
G = "https://news.google.com/rss/search?q=%s&hl=en-US&gl=US&ceid=US:en"
FEEDS = {  # name: (address, seconds between looks)
    "fed": ("https://www.federalreserve.gov/feeds/press_all.xml", 10), "ofac": ("https://home.treasury.gov/system/files/126/ofac.xml", 30), "wgc": ("https://www.gold.org/rss.xml", 30), "ecb": ("https://www.ecb.europa.eu/rss/press.html", 20),
    # mining.com, FXStreet, CNBC refuse cloud addresses (403); MarketWatch moved to a host this environment does not allow
    "kitco": ("https://www.kitco.com/news/digest", 15), "google_btc": (G % "bitcoin+when:1h", 30), "google_gold": (G % "gold+price+when:1h", 30), "google_fed": (G % "federal+reserve+OR+inflation+when:1h", 30)}
BTC = re.compile(r"\b(bitcoin|btc|crypto\w*|stablecoins?|etfs?|binance|coinbase|tether)\b", re.I); GOLD = re.compile(r"\b(gold|bullion|xau|precious metals?|central banks?)\b", re.I); MACRO = re.compile(r"\b(fed|fomc|powell|inflation|cpi|payrolls?|jobs report|rate (?:cut|hike)s?|tariffs?|treasury|sanctions?)\b", re.I)
RISK = re.compile(r"\b(hack\w*|exploit\w*|halt\w*|bankrupt\w*|default|emergency|war|attack\w*|missile|invasion|crash\w*|plung\w+|sanctions?|ban(?:s|ned)?|outage|liquidat\w+)\b", re.I); TALK = re.compile(r"\b(price analysis|prediction|predicts?|forecast\w*|could|may|might|why|how to|top \d+|here.?s|technical|resistance|support|outlook|opinion)\b", re.I)
LISTS = re.compile(r"\b(?:gold|silver) (?:rate|price)s? (?:today|this|now)|\b(?:22|24)\s?k?\s?(?:&|carat|k)\b", re.I)     # daily shop-price lists, found in the first live run: no news
words = lambda s: frozenset(w for w in re.findall(r"[a-z]{4,}", s.lower())); log = open(f"{OUT}/events.jsonl", "a"); seen, recent = set(), deque(maxlen=3000); px = deque(maxlen=400000); stat = dict(ticks=0, tick_delay_ms=[], sort_us=[], polls={}, errors={}, alarms=0, stories=0); pending = []
def put(**k): log.write(json.dumps(dict(t=round(time.time(), 3), **k)) + "\n"); log.flush()
def sort(title):
    """asset, risk, talk, repeat: fixed rules only."""
    a = time.perf_counter(); w = words(title); rep = any(len(w & r) >= .6 * max(1, min(len(w), len(r))) for r in recent if len(w) > 2); r = dict(asset=[n for n, p in (("Bitcoin", BTC), ("Gold", GOLD), ("Macro", MACRO)) if p.search(title)], risk=bool(RISK.search(title)), talk=bool(TALK.search(title) or LISTS.search(title)), repeat=rep); recent.append(w); stat["sort_us"].append((time.perf_counter() - a) * 1e6); return r
def price(t):
    """Last price at or before t."""
    for s, p in reversed(px):
        if s <= t: return p
    return None
def parse(name, b):
    if name == "kitco":
        for m in re.finditer(r'"title":"((?:[^"\\]|\\.){15,250})"[^{}]{0,900}?"(?:createdAt|publishedAt|updatedAt)":"([^"]+)"', b): yield html.unescape(m[1].encode().decode("unicode_escape", "ignore")), m[2]
        return
    for it in ET.fromstring(b.encode()).iter():
        if it.tag.split("}")[-1] in ("item", "entry"): f = {c.tag.split("}")[-1]: (c.text or "").strip() for c in it}; yield html.unescape(f.get("title", "")), f.get("pubDate") or f.get("published") or f.get("updated") or f.get("date")
def when(s):
    if not s: return None
    try: return email.utils.parsedate_to_datetime(s).timestamp()
    except Exception:
        import datetime as dt
        try: d = dt.datetime.fromisoformat(s.replace("Z", "+00:00")); return (d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)).timestamp()
        except Exception: return None
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=15).read().decode("utf8", "replace")
async def feed(name, u, every):
    first = True; bad = 0
    while time.time() - START < MIN * 60:
        a = time.time()
        try:
            b = await asyncio.to_thread(fetch, u); now = time.time(); stat["polls"].setdefault(name, []).append(now - a)
            for title, pub in parse(name, b):
                k = (name, title)
                if not title or k in seen: continue
                seen.add(k); p = when(pub)
                if first: recent.append(words(title)); continue
                s = sort(title); stat["stories"] += 1; q, q0 = price(now), price(p) if p else None; put(kind="story", feed=name, title=title[:200], published=p, late_s=round(now - p, 1) if p else None, move_done_pct=round(100 * math.log(q / q0), 4) if q and q0 else None, **s)
                if s["asset"] and not s["talk"] and not s["repeat"]: pending.append((now, p, "story", name))
            first = False; bad = 0
        except Exception as e: stat["errors"][name] = repr(e)[:90]; bad += 1
        await asyncio.sleep(max(1, every * min(8, 2 ** bad) - (time.time() - a)))
async def stream():
    msg = json.dumps(dict(jsonrpc="2.0", id=1, method="public/subscribe", params=dict(channels=["ticker.BTC-PERPETUAL.100ms"])))
    while time.time() - START < MIN * 60:
        try:
            async with websockets.connect("wss://www.deribit.com/ws/api/v2", ssl=ssl.create_default_context(), open_timeout=15, proxy=True) as w:
                await w.send(msg); put(kind="stream", state="connected")
                while time.time() - START < MIN * 60:
                    m = json.loads(await asyncio.wait_for(w.recv(), 20)); d = m.get("params", {}).get("data")
                    if d: now = time.time(); px.append((now, d["last_price"] if not d.get("best_bid_price") else (d["best_bid_price"] + d["best_ask_price"]) / 2)); stat["ticks"] += 1; stat["tick_delay_ms"].append(1000 * now - d["timestamp"])
        except Exception as e:
            stat["errors"]["stream"] = repr(e)[:160]
            try: r = json.loads(await asyncio.to_thread(fetch, "https://futures.kraken.com/derivatives/api/v3/tickers/PF_XBTUSD"))["ticker"]; px.append((time.time(), (r["bid"] + r["ask"]) / 2)); stat["ticks"] += 1
            except Exception as f: stat["errors"]["fallback"] = repr(f)[:90]
            await asyncio.sleep(2)
async def alarm():
    """Sudden move: 60-second change above 5 times its usual size over the last 30 minutes (and at least 0.15%)."""
    last = 0
    while time.time() - START < MIN * 60:
        await asyncio.sleep(1); now = time.time()
        if len(px) < 50 or now - px[0][0] < 300: continue
        g = [price(now - 60 * i) for i in range(31)]; g = [x for x in g if x]; r = [math.log(a / b) for a, b in zip(g, g[1:])]
        if len(r) > 5 and abs(r[0]) > max(5 * stt.pstdev(r[1:]), .0015) and now - last > 600: last = now; stat["alarms"] += 1; put(kind="alarm", move_pct=round(100 * r[0], 3)); pending.append((now, now - 60, "alarm", "price"))
async def after():
    """Size of the move from publication to detection, and in the 5, 15 and 30 minutes after it."""
    done = set()
    while time.time() - START < MIN * 60:
        await asyncio.sleep(15); now = time.time()
        for i, (t, p, kind, f) in enumerate(pending):
            for m in (5, 15, 30):
                if (i, m) not in done and now >= t + 60 * m: done.add((i, m)); a, b = price(t), price(t + 60 * m); put(kind="after", of=kind, feed=f, seen=round(t, 1), minutes=m, move_pct=round(100 * math.log(b / a), 4) if a and b else None)
async def main():
    await asyncio.gather(stream(), alarm(), after(), *(feed(n, *v) for n, v in FEEDS.items())); q = lambda x, f: round(sorted(x)[min(len(x) - 1, int(f * len(x)))], 3) if x else None
    json.dump(dict(minutes=MIN, price_updates=stat["ticks"], stream_delay_ms_median_p90=[q(stat["tick_delay_ms"], .5), q(stat["tick_delay_ms"], .9)], sorting_microseconds_median_p90=[q(stat["sort_us"], .5), q(stat["sort_us"], .9)], feeds={k: dict(looks=len(v), seconds_median=q(v, .5)) for k, v in stat["polls"].items()}, errors=stat["errors"], stories=stat["stories"], alarms=stat["alarms"]), open(f"{OUT}/summary.json", "w"), indent=1)
asyncio.run(main())
