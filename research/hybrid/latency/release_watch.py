"""LAT-1 FL-2: capture a scheduled release from the primary source with 1-second polling.

python release_watch.py --at 2026-12-23T13:30:00Z --name bea_gdp_pce_20261223 \
    --url https://www.bea.gov/news/current-releases [--url ...]
Polls every --every seconds from --before s before to --after s after the release time. For each URL it records
every poll (status, server Date header, content hash, latency of the request) and the first poll whose content
differs from the pre-release content = first_observable as seen from here. Output: forward/releases/<name>.jsonl and
a one-line summary in forward/releases/summary.csv (capture_delay_s = first change - scheduled time; blank = missed).
"""
import argparse, hashlib, json, re, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (MINT research release-latency probe; paper only)", "Cache-Control": "no-cache"}


def fetch(url):
    t0 = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=8) as r:
            body = r.read()
            return r.status, r.headers.get("Date"), body, time.time() - t0
    except Exception as e:
        return getattr(e, "code", 0) or 0, None, str(e).encode(), time.time() - t0


def norm(body):
    """Hash only visible text (pages carry rotating tokens/timestamps in scripts)."""
    s = body.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    return hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--at", required=True); ap.add_argument("--name", required=True)
    ap.add_argument("--url", action="append", required=True)
    ap.add_argument("--before", type=int, default=60); ap.add_argument("--after", type=int, default=120)
    ap.add_argument("--every", type=float, default=1.0)
    a = ap.parse_args()
    at = datetime.fromisoformat(a.at.replace("Z", "+00:00")).timestamp()
    out = Path(__file__).resolve().parent / "forward" / "releases"; out.mkdir(parents=True, exist_ok=True)
    while time.time() < at - a.before:
        time.sleep(min(30, at - a.before - time.time()))
    base, first, log = {}, {}, (out / f"{a.name}.jsonl").open("a")
    while time.time() < at + a.after:
        tick = time.time()
        for u in a.url:
            st, date, body, lat = fetch(u)
            h = norm(body) if st == 200 else None
            now = time.time()
            if h and u not in base and now < at:
                base[u] = h
            changed = bool(h and u in base and h != base[u])
            if changed and u not in first:
                first[u] = now
            log.write(json.dumps(dict(t=datetime.fromtimestamp(now, timezone.utc).isoformat(), url=u, status=st,
                                      server_date=date, hash=h, req_s=round(lat, 3), changed=changed)) + "\n")
        time.sleep(max(0, a.every - (time.time() - tick)))
    log.close()
    sf = out / "summary.csv"
    new = not sf.exists()
    with sf.open("a") as f:
        if new:
            f.write("name,url,scheduled_utc,first_change_utc,capture_delay_s,had_baseline\n")
        for u in a.url:
            fc = first.get(u)
            f.write(f"{a.name},{u},{a.at},{datetime.fromtimestamp(fc, timezone.utc).isoformat() if fc else ''},"
                    f"{round(fc - at, 1) if fc else ''},{u in base}\n")
    print(open(sf).read())


if __name__ == "__main__":
    main()
