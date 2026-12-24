"""Economic calendars with a consensus field, dated by git history.
A) pakonda/FxCalendar, branch gh-pages: Forex Factory day pages saved by a scheduled job each midnight UTC, Nov 2019 to Oct 2020.
B) krishangguptafibonacciresearch/TradingEconomicsCalendar: Trading Economics US calendar saved about hourly, from Jan 2025.
C) Hugging Face Ehsanrs2/Forex_Factory_Calendar: one scrape of April 2025 covering 2007 to 7 April 2025 (no proof of time in itself).
D) EPSOFT/dataset-forexfactory: one scrape of March 2023 of the same pages, to see if old forecasts are edited later.
Raw values are third-party content: they stay in /tmp, only counts and errors go to the repo.
Usage: consensus.py a|b|c|d   (repos cloned bare into <raw>/gh first)"""
import io, json, os, re, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import ROOT, OUT
GH = f"{ROOT}/gh"


def git(repo, *a):
    return subprocess.run(["git", "-C", f"{GH}/{repo}.git", *a], capture_output=True, check=True).stdout


def num(x):
    """'1.2%' '215K' '-0.4B' '<0.1%' -> float in units of the suffix; None when empty."""
    m = re.match(r"^[<>$]*(-?[\d.,]+)\s*([%KMBT]?)", str(x).strip().replace("$", ""))
    return np.nan if not m or m.group(1) in (".", "-", ",") else float(m.group(1).replace(",", ""))


def cat(repo, refs):
    """Many blobs with one git process."""
    p = subprocess.Popen(["git", "-C", f"{GH}/{repo}.git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for r in refs:
        p.stdin.write((r + "\n").encode()); p.stdin.flush()
        h = p.stdout.readline().split(); b = p.stdout.read(int(h[2])); p.stdout.read(1)
        yield r, b
    p.stdin.close()


def snaps_a():
    log = git("FxCalendar", "log", "gh-pages", "--reverse", "--format=C %H %cI", "--raw", "--no-abbrev", "--diff-filter=AM").decode().splitlines()
    ref, seen = [], set()
    for l in log:
        if l.startswith("C "):
            t = l.split()[2]
        elif l.startswith(":") and "date/" in l:
            b = l.split()[3]
            if b not in seen:
                seen.add(b); ref.append((b, t))
    rows = []
    for (b, t), (_, raw) in zip(ref, cat("FxCalendar", [x[0] for x in ref])):
        j = json.loads(raw)
        if isinstance(j, list):  # first days: a plain list, no run time inside
            j = dict(timestamp=t, events=j)
        rows += [(t, j.get("timestamp", t), e["event_id"], e["currency"], e["event"], e.get("event_dt"), e["actual"], e["forecast"], e["previous"], pit.sha(raw)) for e in j["events"]]
    d = pd.DataFrame(rows, columns="commit snap id ccy event at actual forecast previous sha256".split())
    for c in ("commit", "snap", "at"):
        d[c] = pd.to_datetime(d[c], utc=True, format="ISO8601")
    d = d[d["at"].notna()]  # the first test days stored no event time
    d.to_parquet(f"{ROOT}/snap_a.parquet"); return d


def snaps_b():
    """US sheet; one snapshot per 3 hours is enough, plus the last one before 12:30/13:30 UTC release times comes from the hourly rate."""
    log = git("TradingEconomicsCalendar", "log", "--reverse", "--format=C %H %cI", "--raw", "--no-abbrev", "--diff-filter=AMR", "--until=2025-06-30T23:00:00Z", "--", "Input_data").decode().splitlines()
    ref, seen = [], set()
    for l in log:
        if l.startswith("C "):
            t = l.split()[2]
        elif l.startswith(":") and "EST_US_trad" in l:
            b = l.split()[3]
            if b not in seen:
                seen.add(b); ref.append((b, t))
    T = pd.to_datetime([t for _, t in ref], utc=True); hr = T.hour
    keep = [i for i in range(len(ref)) if hr[i] in (0, 7, 11, 12, 13, 14)]
    print("blobs", len(ref), "read", len(keep), ref[0][1], ref[-1][1], flush=True)
    import openpyxl
    rows, state = [], {}
    for k, (i, (_, raw)) in enumerate(zip(keep, cat("TradingEconomicsCalendar", [ref[i][0] for i in keep]))):
        ws = openpyxl.load_workbook(io.BytesIO(raw), read_only=True).active
        day = None
        h = pit.sha(raw)
        for r in ws.iter_rows(min_row=1, values_only=True):
            a = str(r[0])
            m = re.match(r"^\w+ (\w+ \d+ \d{4})", a)
            if m:
                day = m.group(1); continue
            if day is None or not r[1] or not re.match(r"\d\d:\d\d [AP]M", a):
                continue
            key = (day, a, str(r[1])); v = tuple("" if x is None else str(x) for x in r[2:6])
            if state.get(key) != v:
                state[key] = v; rows.append((ref[i][1], *key, *v, h))
        if k % 100 == 0:
            print(k, len(rows), flush=True)
    d = pd.DataFrame(rows, columns="commit day time event actual previous consensus forecast sha256".split())
    d["commit"] = pd.to_datetime(d.commit, utc=True)
    d.to_parquet(f"{ROOT}/snap_b.parquet"); return d


if __name__ == "__main__":
    d = {"a": snaps_a, "b": snaps_b}[sys.argv[1]]()
    print(d.shape); print(d.iloc[len(d) // 2].to_string())
