"""Second-source checks. Writes verification.csv: source, what, n_checked, n_mismatch, against."""
import glob, gzip, json, os, re, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from info import first
from net import get, OUT, ROOT
V = []


def add(src, what, n, bad, against, note=""):
    V.append(dict(source=src, what=what, n_checked=int(n), n_mismatch=int(bad), against=against, note=note)); print(V[-1], flush=True)


# 1. ALFRED first prints and stamps against figures and embargo lines parsed from the original press releases (Hugging Face ZipLime, Apache-2.0)
z = pd.read_parquet(f"{ROOT}/zl/events.parquet"); z = z[z.release_at < pit.CUT]
M = {"CPIAUCSL": ("CPI_ALL_MOM", "pct", .0501), "CPILFESL": ("CPI_CORE_MOM", "pct", .0501), "PAYEMS": ("NONFARM_PAYROLLS_CHANGE", "diff", .5), "UNRATE": ("UNEMPLOYMENT_RATE", "lvl", .01), "PCEPILFE": ("CORE_PCE_PRICE_MOM", "pct", .0501),
     "PCEPI": ("PCE_PRICE_MOM", "pct", .0501), "RSAFS": ("RETAIL_SALES_MOM", "pct", .0501), "ICSA": ("INITIAL_JOBLESS_CLAIMS", "k", .01), "A191RL1Q225SBEA": ("REAL_GDP_QOQ_SAAR", "lvl", .01)}
Z = "original releases as parsed by ZipLime/us-economic-events"
for s, (n, how, tol) in M.items():
    if not os.path.exists(f"{OUT}/alfred_{s}.parquet"):
        continue
    f = first(s, how); y = z[z.indicator == n].copy(); y["d"] = y.release_at.dt.date; f["d"] = f.t.dt.date; y = y.drop_duplicates("d")
    m = f.merge(y, on="d"); a = m.actual / (1000 if how in ("diff", "k") else 1); bad = (m.x - a).abs() > tol
    add(f"alfred.{s}", "first value", len(m), bad.sum(), Z, "; ".join(f"{r.d}: {r.x:g} vs {v:g}" for r, v in zip(m[bad].itertuples(), a[bad]))[:160])
    add(f"alfred.{s}", "release minute", len(m), (m.t != m.release_at).sum(), Z)
    w = y[(y.d >= f.d.min()) & ~y.d.isin(pit.load(f"{OUT}/alfred_{s}.parquet").release_time_utc.dt.date)]; add(f"alfred.{s}", "release dates in the second source that ALFRED lacks", len(y[y.d >= f.d.min()]), len(w), Z, ", ".join(map(str, w.d.head(5))))
# 2. ALFRED dates against FRED's own release calendar
for rid, s in ((10, "CPIAUCSL"), (50, "PAYEMS"), (9, "RSAFS"), (54, "PCEPI")):
    if os.path.exists(f"{OUT}/alfred_{s}.parquet"):
        t = get(f"https://fred.stlouisfed.org/releases/calendar?rid={rid}&vs=2023-01-01&ve=2024-12-31&view=year").decode("utf-8", "replace")
        cal = {pd.to_datetime(x).date() for x in re.findall(r"(?:Monday|Tuesday|Wednesday|Thursday|Friday) (\w+ \d{1,2}, \d{4})", t)}
        f = pit.load(f"{OUT}/alfred_{s}.parquet"); d = set(f[f.first_print].release_time_utc.dt.date); d = {x for x in d if cal and min(cal) <= x <= max(cal)}
        add(f"alfred.{s}", "release date", len(d), len(d - cal), "FRED release calendar", str(sorted(d - cal)[:4]))
# 3. Fed list times against the line printed on the page
f = pit.load(f"{OUT}/fed_fomc.parquet"); f = f[(f.series_id == "fed.fomc_statement") & (f.stamp_quality == "exact")]; n = b = 0; note = []
for r in f.itertuples():
    m = re.search(r"release at\s+(\d+):(\d\d)\s+([ap])\.m\.", get(r.source_url).decode("utf-8", "replace"))
    if m:
        n += 1; loc = r.release_time_utc.tz_convert("America/New_York"); h = int(m[1]) % 12 + (12 if m[3] == "p" else 0)
        if (loc.hour, loc.minute) != (h, int(m[2])):
            b += 1; note.append(f"{loc:%Y-%m-%d %H:%M} vs {h}:{m[2]}")
add("fed.fomc_statement", "release minute", n, b, "line printed on the statement page", "; ".join(note[:4]))
# 4. Kalshi settlement value against ALFRED first print
for ks, s, how, k in (("KXCPI", "CPIAUCSL", "pct", 1), ("KXCPICORE", "CPILFESL", "pct", 1), ("KXPAYROLLS", "PAYEMS", "diff", 1000), ("KXU3", "UNRATE", "lvl", 1), ("KXPCECORE", "PCEPILFE", "pct", 1), ("KXGDP", "A191RL1Q225SBEA", "lvl", 1)):
    p = f"{ROOT}/kalshi_{ks}.json"
    if os.path.exists(p) and os.path.exists(f"{OUT}/alfred_{s}.parquet"):
        x = first(s, how); x["d"] = x.t.dt.date; x = x.drop_duplicates("d").set_index("d").x; n = b = 0; note = []
        for t, e in json.load(open(p)).items():
            m = [q for q in e["markets"] if q["expiration_value"] not in (None, "")]
            v = re.sub(r"[^\d.\-]", "", str(m[0]["expiration_value"])) if m else ""
            d = min(pit.ts(q["close_time"]) for q in m).date() if m else None
            if d in x.index and v not in ("", "-", "."):
                v = float(v); v = v / k if abs(v) > 2000 else v; n += 1
                if abs(v - x[d]) > .051:
                    b += 1; note.append(f"{t}: {v:g} vs {x[d]:.2f}")
        add(f"kalshi.{ks}", "settled value", n, b, "ALFRED first print", "; ".join(note[:5]))
# 5. Cleveland file against the copies MINT's collector saved earlier (is old history ever rewritten?)
now = json.loads(get("https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_month.json?sc_lang=en"))
for r in sys.argv[1:2]:
    ls = [x for x in subprocess.run(["git", "-C", "/home/user/mw", "ls-tree", "-r", "--name-only", r, "research/hybrid/anticipation/forward"], capture_output=True, text=True).stdout.split() if "cleveland" in x]
    old = json.loads(gzip.decompress(subprocess.run(["git", "-C", "/home/user/mw", "show", f"{r}:{ls[0]}"], capture_output=True).stdout))
    old = old.get("month", old) if isinstance(old, dict) else old
    q = lambda D: {(b["chart"]["subcaption"], s["seriesname"], i): x.get("value") for b in D for s in b["dataset"] for i, x in enumerate(s["data"]) if "Actual" not in s["seriesname"]}
    if isinstance(old, list):
        A, B = q(old), q(now); c = [k for k in A if A[k] not in (None, "")]
        add("cleveland", "daily nowcast values", len(c), sum(A[k] != B.get(k) for k in c), f"copy saved by MINT's collector, {ls[0].split('/')[-2]}")
    else:
        print("collector file has other shape", type(old), list(old)[:5])
pd.DataFrame(V).to_csv(f"{HERE}/verification.csv", index=False)
