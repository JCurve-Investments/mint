"""Fund sizes, addition to research/collect/funds.py: fills days that the daily collector missed, only where a fund company itself still shows them. Collection only.

  python3 -B flows_extra.py fill <private folder>      adds lines to <folder>/extra-<YYYY-MM>.jsonl; prints names and days, never a value
  python3 -B flows_extra.py missing <private folder>   which fund has no figure for which day (names and days only)

  GLD, GLDM   ounces and net assets of every past day      State Street's own archive (spdrgoldshares.com)
  IBIT        shares outstanding and Bitcoin held          iShares' "latest holdings" file: the newest day only, sometimes one day behind the page
No source from here: FBTC, GBTC, BITB (FUNDFLOWS.md); IAU offers no such file, only the page the daily collector reads; ARKB's file has stood still since 15 Dec 2026. Nothing is estimated: a day without a figure from the company stays missing.
A line is written once: fund, day, figures, source, time fetched, "fills": true. The companies do not allow redistribution, so a folder inside the repository is refused."""
import csv, datetime as dt, glob, io, json, os, re, sys, time, urllib.request
REPO = os.path.dirname(os.path.abspath(__file__))
while REPO != "/" and not os.path.exists(REPO + "/.git"): REPO = os.path.dirname(REPO)
REPO = os.path.realpath(REPO if REPO != "/" else os.path.dirname(os.path.abspath(__file__))); SINCE = dt.date(2026, 12, 1); FUNDS = ("IBIT", "FBTC", "GBTC", "ARKB", "BITB", "GLD", "GLDM", "IAU")
SPDR = "https://api.spdrgoldshares.com/api/v1/historical-archive?product={}&exchange=NYSE&lang=en"; ISHARES = {"IBIT": "https://www.ishares.com/us/products/333011/ishares-bitcoin-trust-etf/latest-holdings.csv"}
CLOSED = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}
def get(url):
    for i in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except urllib.error.HTTPError: raise                                   # a refusal is an answer
        except OSError as e: error = e; time.sleep(5)
    raise error
num = lambda s: float(str(s).strip().strip('"').replace(",", "").replace("$", ""))
def archive(book):
    """{day: figures} from the archive's rows"""
    rows = [r for r in book if r and r[0]]; a, b = rows[0].index("Total Ounces of Gold in the Trust"), rows[0].index("Total Net Asset Value in the Trust"); out = {}
    for r in rows[1:]:
        if isinstance(r[a], (int, float)) and isinstance(r[b], (int, float)) and r[a] > 0 and r[b] > 0: out[dt.datetime.strptime(str(r[0]), "%d-%b-%Y").date()] = {"ounces": float(r[a]), "assets": float(r[b])}
    return out
def spdr(name):
    import openpyxl
    return archive(next(s for s in openpyxl.load_workbook(io.BytesIO(get(SPDR.format(name.lower()))), read_only=True) if "Archive" in s.title).iter_rows(values_only=True))
def holdings(text):
    """{day: figures} from the holdings file; refuses a file that does not say its day and share count"""
    m, n = re.search(r'Fund Holdings as of,"([^"]+)"', text), re.search(r'Shares Outstanding,"([^"]+)"', text); L = text.splitlines(); i = next(k for k, l in enumerate(L) if l.startswith("Ticker,")); R = [r for r in csv.DictReader(L[i:]) if (r.get("Asset Class") or "") == "Alternative" or "GOLD" in (r.get("Name") or "").upper()]
    if not m or not n or len(R) != 1 or num(n[1]) <= 0 or num(R[0]["Quantity"]) <= 0: raise ValueError("the file has another form")
    return {dt.datetime.strptime(m[1], "%b %d, %Y").date(): {"shares": num(n[1]), "held": num(R[0]["Quantity"])}}
def known(folder):
    """fund-days with a figure: from the daily collector and from this program"""
    H = set()
    for f in glob.glob(f"{folder}/*.jsonl"):
        for l in open(f):
            if not l.strip(): continue
            r = json.loads(l)
            if "fills" in r: H.add((r["fund"], r["day"])); continue
            for name, v in (r.get("funds") or {}).items():
                D = [x for k, x in v.items() if k.endswith("date")]
                if D: H.add((name, min(D)))
    return H
def days(today):
    d = SINCE
    while d < today:
        if d.weekday() < 5 and str(d) not in CLOSED: yield d
        d += dt.timedelta(1)
def fill(folder):
    now = dt.datetime.now(dt.timezone.utc); H = known(folder); want = set(days(now.date())); new = []; errors = {}
    for name in ("GLD", "GLDM", "IBIT"):
        lack = [d for d in want if (name, str(d)) not in H]
        if not lack: continue
        try:
            X = spdr(name) if name in ("GLD", "GLDM") else holdings(get(ISHARES[name]).decode("utf-8-sig", "replace"))
            new += [dict(fund=name, day=str(d), **X[d], source="archive of State Street, spdrgoldshares.com" if name[0] == "G" else "holdings file, ishares.com", fetched=now.isoformat(timespec="seconds"), fills=True) for d in sorted(lack) if d in X]
        except Exception as e: errors[name] = repr(e)[:120]
        time.sleep(2)
    if new:
        with open(f"{folder}/extra-{now:%Y-%m}.jsonl", "a") as f: f.write("".join(json.dumps(r) + "\n" for r in new))
        if known(folder) < H | {(r["fund"], r["day"]) for r in new}: sys.exit("the folder did not keep the new lines")
    for name in FUNDS:
        D = [r["day"] for r in new if r["fund"] == name]
        if D: print(f"filled {name}: {len(D)} days, {D[0]} to {D[-1]}")
    print("nothing to fill" if not new else f"{len(new)} fund-days filled", "| errors:", json.dumps(errors) if errors else "none"); return 1 if errors else 0
def missing(folder):
    H = known(folder); W = list(days(dt.datetime.now(dt.timezone.utc).date()))
    for name in FUNDS: L = [str(d) for d in W if (name, str(d)) not in H]; print(f"{name}: {len(L)} of {len(W)} days missing" + (f" ({L[0]} to {L[-1]})" if L else ""))
    return 0
if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("fill", "missing"): sys.exit(__doc__)
    p = os.path.realpath(sys.argv[2])
    if (p + os.sep).startswith(REPO + os.sep): sys.exit("REFUSED: these figures must stay out of the public repository")
    if not os.path.isdir(p): sys.exit("no such folder")
    sys.exit({"fill": fill, "missing": missing}[sys.argv[1]](p))
