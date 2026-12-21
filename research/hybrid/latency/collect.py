"""LAT-1 Part 4 / FL-1: forward latency collector (paper research, read-only, free sources).

Polls primary sources and outlet feeds directly and appends every NEW item to forward/items.jsonl with
first_seen (UTC, when this collector first saw it) and published (the source's own timestamp).
delay = first_seen - published. The live bot's Google News path is compared later (analyse_forward.py).

Usage:  python collect.py                 one pass
        python collect.py --loop 60 --minutes 50    poll every 60 s for 50 minutes
Sources that the network blocks are logged as errors in forward/polls.jsonl and skipped.
"""
import argparse, email.utils, hashlib, json, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent / "forward"
UA = {"User-Agent": "Mozilla/5.0 (MINT research latency collector; paper only)"}

RSS = {   # name -> (url, asset tags); add outlets here as the environment allows them
    "fed_press_all": ("https://www.federalreserve.gov/feeds/press_all.xml", "Gold,Bitcoin"),
    "fed_speeches": ("https://www.federalreserve.gov/feeds/speeches.xml", "Gold,Bitcoin"),
    "wgc": ("https://www.gold.org/rss.xml", "Gold"),
    "treasury_ofac": ("https://home.treasury.gov/system/files/126/ofac.xml", "Gold,Bitcoin"),
    # needs host allowlisting (requested 21 Dec 2026); skipped with an error until then
    "cnbc_markets": ("https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258", "Gold,Bitcoin"),
    "fxstreet": ("https://www.fxstreet.com/rss/news", "Gold"),
    "mining_com": ("https://www.mining.com/feed/", "Gold"),
    "ecb_press": ("https://www.ecb.europa.eu/rss/press.html", "Gold"),
}


def bot_google_feeds():
    """The live bot's own gold searches (factors.json x sources.json site: groups, as common.approved_site_entries
    builds them), each run twice: when:7d (what the bot uses for gold) and when:1d (what it uses for Bitcoin).
    Same query, same time, so the two windows can be compared directly (cause b)."""
    from urllib.parse import quote_plus
    root = Path(__file__).resolve().parents[3]
    srcs = [s for s in json.loads((root / "sources.json").read_text())["sources"] if "Gold" in s["assets"]]
    news = sorted([s for s in srcs if "news" in s["type"] or "data" in s["type"]],
                  key=lambda s: 0 if "specialist" in s["type"] else 1)
    doms = list(dict.fromkeys(s["domain"] for s in news))
    facs = [f for f in json.loads((root / "factors.json").read_text())["factors"] if f["asset"] == "Gold" and f.get("search")]
    feeds = {}
    for f in facs:
        for i in range(0, len(doms), 7):
            sites = " OR ".join(f"site:{d}" for d in doms[i:i + 7])
            for w in (7, 1):
                q = quote_plus(f"{f['search']} ({sites}) when:{w}d")
                feeds[f"gnews_{f['id']}_g{i // 7}_{w}d"] = (f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en", "Gold")
    return feeds


RSS.update(bot_google_feeds())


def get(url, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def to_utc(s):
    if not s:
        return None
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(re.sub(r"([+-]\d\d)(\d\d)$", r"\1:\2", s.replace("Z", "+00:00")))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc).isoformat()


def rss_items(name, url, assets):
    root = ET.fromstring(get(url).encode("utf-8"))
    out = []
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in ("item", "entry"):
            continue
        f = {c.tag.split("}")[-1]: (c.text or "").strip() for c in it}
        link = f.get("link") or next((c.get("href") for c in it if c.tag.split("}")[-1] == "link"), "")
        pub = f.get("pubDate") or f.get("published") or f.get("updated") or f.get("date")
        out.append(dict(source=name, title=f.get("title", ""), url=link, published=to_utc(pub), assets=assets))
    return out


def kitco_items():
    """Kitco digest page (no official RSS): Kitco News articles, the Reuters/other 'off the wire' list and street talk."""
    html = get("https://www.kitco.com/news/digest")
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)
    out = []
    for q in json.loads(m.group(1))["props"]["pageProps"]["dehydratedState"]["queries"]:
        key = q.get("queryKey", ["?"])[0]
        data = q["state"]["data"]
        for v in data.values():
            for it in (v.get("items") or []) if isinstance(v, dict) else []:
                src = it.get("source")
                src = src.get("name") if isinstance(src, dict) else src
                out.append(dict(source=f"kitco_{key}", outlet=src, title=it.get("title", ""),
                                url=it.get("url") or ("https://www.kitco.com" + it.get("urlAlias", "")),
                                published=to_utc(it.get("createdAt")), assets="Gold,Bitcoin"))
    return out


def poll(seen, ok_before, with_google=True):
    """One pass over every source. Items from a source's first successful poll are backlog (initial=True):
    their first_seen is not a detection time and they are excluded from delay statistics."""
    now = datetime.now(timezone.utc).isoformat()
    new, log = [], []
    jobs = [("kitco_digest", kitco_items)] + [(n, (lambda n=n, u=u, a=a: rss_items(n, u, a))) for n, (u, a) in RSS.items()]
    for name, fn in jobs:
        if name.startswith("gnews_") and not with_google:
            continue                # Google News every 5th pass only (the live bot's own 5-minute cadence)
        t0 = time.time()
        try:
            items = fn()
            log.append(dict(t=now, source=name, ok=True, n=len(items), sec=round(time.time() - t0, 2)))
        except Exception as e:      # blocked host, parse error: record and move on
            log.append(dict(t=now, source=name, ok=False, err=str(e)[:200], sec=round(time.time() - t0, 2)))
            continue
        initial = name not in ok_before
        ok_before.add(name)
        for it in items:
            k = hashlib.sha1((it["source"] + "|" + (it["url"] or it["title"])).encode()).hexdigest()[:16]
            if k in seen:
                continue
            seen.add(k)
            it.update(key=k, first_seen=now, initial=initial, poll_source=name)
            new.append(it)
    return new, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loop", type=int, default=0, help="seconds between polls (0 = one pass)")
    ap.add_argument("--minutes", type=float, default=50)
    ap.add_argument("--run", default="", help="write to forward/runs/<run>/ (scheduled windows; fresh state)")
    a = ap.parse_args()
    d = HERE / "runs" / a.run if a.run else HERE
    d.mkdir(parents=True, exist_ok=True)
    items_f, polls_f, state_f = d / "items.jsonl", d / "polls.jsonl", d / "state.json"
    st = json.loads(state_f.read_text()) if state_f.exists() else {"seen": [], "ok_sources": []}
    seen, ok_before = set(st["seen"]), set(st["ok_sources"])
    end = time.time() + a.minutes * 60
    n = 0
    while True:
        new, log = poll(seen, ok_before, with_google=(n % 5 == 0))
        n += 1
        with items_f.open("a") as f:
            for it in new:
                f.write(json.dumps(it) + "\n")
        with polls_f.open("a") as f:
            for r in log:
                f.write(json.dumps(r) + "\n")
        state_f.write_text(json.dumps({"seen": sorted(seen), "ok_sources": sorted(ok_before)}))
        print(datetime.now(timezone.utc).strftime("%H:%M:%S"), "new", len(new),
              "errors", [r["source"] for r in log if not r["ok"]], flush=True)
        if not a.loop or time.time() + a.loop > end:
            break
        time.sleep(a.loop)


if __name__ == "__main__":
    main()
