"""Federal Reserve texts with public times: FOMC statements and minutes from 2000, speeches from 2006, testimony, all press releases from 2006.
Text goes to <raw>/fedtext (outside the repo). The library keeps link, title, hash, word count; statements also get a word difference.
Times: the Fed's own press list prints the minute for most releases since about 2007 (exact). Entries with a date only: day_only,
usable from the end of the New York day; statements without a minute get the documented usual hour and the mark 'inferred'.
Usage: fed.py [all]   (without 'all' speeches are skipped)"""
import difflib, html, json, os, re, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import get, OUT, ROOT, Refused
B = "https://www.federalreserve.gov"; T = f"{ROOT}/fedtext"; os.makedirs(T, exist_ok=True)


def words(raw):
    """Plain body text of a Fed page."""
    t = raw.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style|noscript|head|nav|footer).*?</\1>", " ", t)
    i = t.find('id="article"')
    if i > 0:
        j = min([x for x in (t.find('id="lastUpdate"', i), t.find('class="panel panel-related', i), t.find("<!-- /article", i), len(t)) if x > 0]); t = t[i + 13:j]
    t = html.unescape(re.sub(r"(?s)<!--.*?-->|<[^>]+>|-->", " ", t))
    return re.sub(r"\s+", " ", t).strip()


def body(x):
    """Statement proper: from the release line to the vote list."""
    x = re.sub(r"^.*?(For (immediate )?release( at [\d:]+ [ap]\.m\. \w+)?|Release Date: \w+ \d+, \d{4})( For immediate release)?( Share)?", "", x, count=1)
    return re.split(r"Voting for (the )?(FOMC )?|Last update|\d{4} Monetary policy", x)[0].strip()


def late(d):
    return d >= "2025-07-01"


def press():
    rows = []
    for x in json.loads(get(f"{B}/json/ne-press.json").decode("utf-8-sig")):
        if x.get("d"):
            rows.append((pd.to_datetime(x["d"], format="mixed"), x["t"], x["pt"], x["l"], "exact" if " " in x["d"].strip() else "day_only"))
    for y in range(2006, 2016):
        t = get(f"{B}/newsevents/pressreleases/{y}all.htm").decode("utf-8", "replace")
        for m in re.finditer(r"(?s)<time[^>]*>\s*(\d+/\d+/\d{4})\s*</time>.*?<a href=\"([^\"]+)\"[^>]*>(.*?)</a>(.*?)(?=<time|$)", t):
            c = re.search(r"eventlist__press[^>]*>\s*(?:<[^>]+>)*([^<]+)", m.group(4))
            rows.append((pd.to_datetime(m.group(1)), re.sub("<[^>]+>|\\s+", " ", html.unescape(m.group(3))).strip(), c.group(1).strip() if c else "", m.group(2), "day_only"))
    d = pd.DataFrame(rows, columns=["t", "title", "group", "l", "stamp_quality"])
    d = d[d.t < "2025-07-01"].drop_duplicates("l")
    d["release_time_utc"] = d.t.dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    d["available_time_utc"] = d.release_time_utc.where(d.stamp_quality == "exact", pit.ny(d.t, "23:59").values)
    d["source_url"] = [l if l.startswith("http") else B + l for l in d.l]
    d["sha256"] = [pit.sha(x) for x in d.title]
    return pit.make(d.drop(columns=["t", "l"]), series_id="fed.press", event_time=d.release_time_utc, value=1.0, unit="release (hash of title)", vintage=d.source_url, kind="text", source="Federal Reserve Board")


def hour(d):
    """Usual statement hour where no minute is printed, from Fed announcements: 14:15, then 12:30 on press-conference days Apr 2011 to Dec 2012, 14:00 from Mar 2013 (Jan 2013: 14:15)."""
    pc = {"2011-04-27", "2011-06-22", "2011-11-02", "2012-01-25", "2012-04-25", "2012-06-20", "2012-09-13", "2012-12-12"}
    return "12:30" if d in pc else "14:15" if d < "2013-03-01" else "14:00"


def fomc(pr):
    st, mi = {}, {}
    pages = [f"fomchistorical{y}.htm" for y in range(2000, 2021)] + ["fomccalendars.htm"]
    for p in pages:
        try:
            t = get(f"{B}/monetarypolicy/{p}").decode("utf-8", "replace")
        except Refused as e:
            print(e); continue
        for m in re.finditer(r'href="([^"]*?(\d{8})a?[^"]*)"[^>]*>\s*(Statement|HTML)\s*</a>', t):
            l, day = m.group(1), m.group(2); day = f"{day[:4]}-{day[4:6]}-{day[6:]}"
            if ("press" in l) and l.endswith(("a.htm", "/", "default.htm")):
                st.setdefault(day, l)
        for m in re.finditer(r'href="([^"]*minutes/?(\d{8})\.htm)"', t):  # the release date stands just before or just after the link
            q = re.findall(r"\(Released ([^)]+)\)", t[m.start() - 130:m.start()]) or re.findall(r"\(Released ([^)]+)\)", t[m.end():m.end() + 250])
            if q:
                mi.setdefault(m.group(2), (m.group(1), q[-1] if len(q) == 1 else q[0]))
    ex = {u.split("/")[-1]: r for u, r, q in zip(pr.source_url, pr.release_time_utc, pr.stamp_quality) if q == "exact"}
    rows = []; prev = ""
    for day, l in sorted(st.items()):
        if late(day):
            continue
        l = re.sub(r"^/newsevents/press/monetary/(\d{8}a)", r"/newsevents/pressreleases/monetary\1", l)
        try:
            raw = get(B + l)
        except Refused as e:
            print(e); continue
        w = body(words(raw)); open(f"{T}/statement_{day}.txt", "w").write(w)
        a, b = re.findall(r"[\w'-]+", prev.lower()), re.findall(r"[\w'-]+", w.lower())
        ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
        add, rem = sum(o[4] - o[3] for o in ops), sum(o[2] - o[1] for o in ops)
        r = ex.get(l.split("/")[-1])
        rows.append(dict(series_id="fed.fomc_statement", event_time=day, release_time_utc=r if r is not None else pit.ny([day], hour(day))[0], stamp_quality="exact" if r is not None else "inferred",
                         value=len(b), added=add if prev else None, removed=rem if prev else None, changed_share=(add + rem) / (len(a) + len(b)) if prev else None, sha256=pit.sha(w), source_url=B + l, title="FOMC statement"))
        prev = w
    for day, (l, rel) in sorted(mi.items()):
        rd = str(pd.to_datetime(re.sub(r"\s+", " ", rel)).date()); day = f"{day[:4]}-{day[4:6]}-{day[6:]}"
        if late(rd):
            continue
        try:
            w = words(get(B + l if l.startswith("/") else l))
        except Refused as e:
            print(e); continue
        open(f"{T}/minutes_{day}.txt", "w").write(w)
        x = [r for u, r in ex.items() if u.startswith("monetary" + rd.replace("-", ""))]
        q = "exact" if len(x) else "scheduled"
        rows.append(dict(series_id="fed.fomc_minutes", event_time=day, release_time_utc=min(x) if len(x) else pit.ny([rd], "14:00")[0], stamp_quality=q, value=len(w.split()), sha256=pit.sha(w), source_url=B + l, title="FOMC minutes"))
    return pit.make(pd.DataFrame(rows), unit="words", vintage="1", kind="text", source="FOMC")


def speeches():
    rows = {}
    for f in ("speeches", "testimony"):
        for x in json.loads(get(f"{B}/json/ne-{f}.json").decode("utf-8-sig")):
            if x.get("d"):
                t = pd.to_datetime(x["d"], format="mixed"); rows[x["l"]] = (t, x["t"], x["s"], f, "scheduled" if t.hour else "day_only")
    for y in range(2006, 2017):
        t = get(f"{B}/newsevents/speech/{y}{'speech' if y < 2011 else '-speeches'}.htm").decode("utf-8", "replace")
        for m in re.finditer(r'(?s)<time[^>]*>\s*(\d+/\d+/\d{4})\s*</time>.*?<a href="([^"]+)"[^>]*>(.*?)</a>.*?news__speaker">\s*(.*?)</p>', t):
            rows.setdefault(m.group(2), (pd.to_datetime(m.group(1)), html.unescape(re.sub("<[^>]+>", "", m.group(3))), m.group(4).strip(), "speeches", "day_only"))
    out = []
    for l, (t, ti, who, f, q) in rows.items():
        if t >= pd.Timestamp("2025-07-01"):
            continue
        try:
            w = words(get(l if l.startswith("http") else B + l, pause=0.1)); n = len(w.split()); h = pit.sha(w)
            open(f"{T}/{f}_{re.sub(r'[^A-Za-z0-9]', '', l.split('/')[-1])}.txt", "w").write(w)
        except (Refused, RuntimeError):
            n, h = float("nan"), "not_fetched"
        r = t.tz_localize("America/New_York").tz_convert("UTC")
        out.append(dict(series_id=f"fed.{f}", event_time=r, release_time_utc=r, available_time_utc=r if q == "scheduled" else pit.ny([t], "23:59")[0], stamp_quality=q, value=n, sha256=h, source_url=l if l.startswith("http") else B + l, vintage=l, title=ti, speaker=who))
    return pit.make(pd.DataFrame(out), unit="words", kind="text", source="Federal Reserve Board")


if __name__ == "__main__":
    p = pit.write(press(), f"{OUT}/fed_press.parquet"); print("press", len(p), p.stamp_quality.value_counts().to_dict(), flush=True)
    f = pit.write(fomc(p), f"{OUT}/fed_fomc.parquet"); print(f.groupby("series_id").agg(n=("value", "size"), first=("event_time", "min"), last=("event_time", "max"), words=("value", "median")), f.groupby(["series_id", "stamp_quality"]).size(), flush=True)
    s = f[f.series_id == "fed.fomc_statement"][["event_time", "release_time_utc", "stamp_quality", "value", "added", "removed", "changed_share", "sha256", "source_url"]]
    s.assign(event_time=s.event_time.dt.date, changed_share=s.changed_share.round(4)).to_csv(f"{HERE}/fomc_statement_changes.csv", index=False)
    if sys.argv[1:] != ["all"]:
        sys.exit()
    s = pit.write(speeches(), f"{OUT}/fed_speeches.parquet"); print(s.groupby(["series_id", "stamp_quality"]).agg(n=("value", "count"), first=("event_time", "min")), flush=True)
