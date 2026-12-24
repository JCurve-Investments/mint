"""Daily sizes of the large Bitcoin and gold funds, read from the fund companies' own public pages.

Repairs the fund part of research/eight/collect.py, which Yahoo refuses with "Too Many Requests" since 23 Dec 2026.
Collection only: nothing is scored, and no value is printed.

usage: python3 -B research/collect/funds.py run <private folder>
The fund companies do not allow their figures to be redistributed, so the folder must never be inside the (public)
repository. One JSON line per run goes to <folder>/<YYYY-MM>.jsonl, with the time it was fetched.

  IBIT, IAU   shares outstanding and net assets          ishares.com
  ARKB        Bitcoin held                               ark-funds.com (its file had stood still since 15 Dec 2026 at the start)
  GLD, GLDM   ounces of gold held and net assets         spdrgoldshares.com (its archive can also be downloaded later)
Not covered: FBTC, GBTC and BITB. The Yahoo collector still tries them."""
import csv, datetime as dt, html, io, json, os, re, sys, time, urllib.request

REPO = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SPDR = "https://api.spdrgoldshares.com/api/v1/historical-archive?product={}&exchange=NYSE&lang=en"


def get(url):
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except Exception as e:
            error = e
            time.sleep(5 * (i + 1))
    raise error


def number(text):
    """'1,234.5' -> 1234.5, '12,345 M' -> 12345000000.0"""
    m = re.fullmatch(r"\$?([\d,]+(?:\.\d+)?)\s*([MB]?)", text.strip())
    if not m: raise ValueError("not a number")
    return float(m[1].replace(",", "")) * {"": 1, "M": 1e6, "B": 1e9}[m[2]]


def ishares(product):
    page = html.unescape(get(f"https://www.ishares.com/us/products/{product}").decode("utf-8", "replace"))
    out = {}
    for key, name in (("sharesOutstanding", "shares"), ("totalNetAssetsFundLevel", "assets")):
        m = re.search(rf'"{key}":\{{"visible":\w+,"label":"[^"]*","formattedValue":"([^"]*)"[^}}]*?"formattedAsOfDate":"([^"]*)"', page)
        if not m: raise ValueError(f"{key} is no longer on the page")
        out[name], out[name + "_date"] = number(m[1]), dt.datetime.strptime(m[2], "%b %d, %Y").date().isoformat()
    return out


def ark():
    rows = csv.DictReader(io.StringIO(get("https://assets.ark-funds.com/fund-documents/funds-etf-csv/ARK_21SHARES_BITCOIN_ETF_ARKB_HOLDINGS.csv").decode("utf-8-sig")))
    r = next(r for r in rows if (r["ticker"] or "").strip() == "BTC")
    return {"bitcoin": number(r["shares"]), "bitcoin_date": dt.datetime.strptime(r["date"], "%m/%d/%Y").date().isoformat()}


def spdr(product):
    import openpyxl
    book = openpyxl.load_workbook(io.BytesIO(get(SPDR.format(product))), read_only=True)
    rows = [r for r in next(s for s in book if "Archive" in s.title).iter_rows(values_only=True) if r[0]]
    ounces, assets = rows[0].index("Total Ounces of Gold in the Trust"), rows[0].index("Total Net Asset Value in the Trust")
    last = next(r for r in reversed(rows) if isinstance(r[ounces], (int, float)) and isinstance(r[assets], (int, float)))
    return {"ounces": float(last[ounces]), "assets": float(last[assets]), "date": dt.datetime.strptime(last[0], "%d-%b-%Y").date().isoformat()}


SOURCES = {"IBIT": lambda: ishares("333011/ishares-bitcoin-trust-etf"), "IAU": lambda: ishares("239561/ishares-gold-trust-fund"), "ARKB": ark, "GLD": lambda: spdr("gld"), "GLDM": lambda: spdr("gldm")}


def run(folder):
    folder = os.path.realpath(folder)
    if (folder + os.sep).startswith(REPO + os.sep): sys.exit("REFUSED: these figures must stay out of the public repository")
    now = dt.datetime.now(dt.timezone.utc); row = {"fetched": now.isoformat(), "funds": {}, "old": {}, "errors": {}}
    for name, read in SOURCES.items():
        try:
            v = read(); oldest = min(x for k, x in v.items() if k.endswith("date"))
            if any(x <= 0 for x in v.values() if isinstance(x, float)): raise ValueError("a value is zero")
            if (now.date() - dt.date.fromisoformat(oldest)).days > 7: row["old"][name] = oldest
            row["funds"][name] = v
        except Exception as e: row["errors"][name] = repr(e)[:200]
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}/{now:%Y-%m}.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
    print("saved:", ", ".join(row["funds"]) or "nothing"); print("not updated by the fund company for over a week:", ", ".join(row["old"]) or "none"); print("errors:", json.dumps(row["errors"]) if row["errors"] else "none")
    return 1 if row["errors"] else 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run": sys.exit(__doc__)
    sys.exit(run(sys.argv[2]))
