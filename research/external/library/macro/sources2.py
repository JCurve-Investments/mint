"""Three official sources that became reachable on 24 December 2026.
  spf       Survey of Professional Forecasters (Philadelphia Fed), medians, with the Fed's own list of release dates. Surveys before 1990 Q3 are left out: their true dates are unknown.
  gdpnow    GDPNow (Atlanta Fed), every published estimate from its own archive. Estimates dated before the public launch in July 2014 are model history, not forecasts anyone could read, and are left out.
  register  Federal Register: SEC, CFTC, Treasury and bank-regulator documents that mention bitcoin, crypto assets, digital assets or virtual currency.
Days without a printed minute count from the end of that New York day. Nothing released from 1 July 2025 is stored.
Usage: sources2.py spf | gdpnow | register | check"""
import datetime as dt, io, json, os, re, sys, urllib.parse
import numpy as np, openpyxl, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import get, OUT
P = "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/"
A = "https://www.atlantafed.org/-/media/Project/Atlanta/FRBA/Documents/research-and-data/data/gdpnow/GDPTrackingModelDataAndForecasts.xlsx"
F = "https://www.federalregister.gov/api/v1/documents.json"
UNITS = dict(CPI="pct saar", CORECPI="pct saar", PCE="pct saar", COREPCE="pct saar", UNEMP="pct", TBILL="pct", TBOND="pct", RGDP="billion USD saar", NGDP="billion USD saar", EMP="thousand")


def days(d):
    d = pd.Series(pd.to_datetime(d)).reset_index(drop=True)
    return dict(release_time_utc=pit.ny(d, "00:00"), available_time_utc=pit.ny(d, "23:59"), vintage=d.dt.strftime("%Y-%m-%d"), stamp_quality="day_only")


def release_dates():
    y, out = None, {}
    for l in get(P + "spf-release-dates.txt").decode("latin1").splitlines():
        m = re.match(r"\s*(\d{4})?\s*Q([1-4])\s+(\d+/\d+/\d+)\**\s+(\d+/\d+/\d+)", l)
        if m:
            y = int(m[1] or y); out[y, int(m[2])] = pd.to_datetime(m[4], format="%m/%d/%y")
    return {k: v for k, v in out.items() if k >= (1990, 3)}


def spf():
    R = release_dates(); u = P + "historical-data/medianLevel.xlsx"; raw = get(u); w = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True); out = []
    for s, unit in UNITS.items():
        r = list(w[s].iter_rows(values_only=True)); h = {c: i for i, c in enumerate(r[0])}
        for x in r[1:]:
            k = (int(x[0]), int(x[1]))
            if k not in R: continue
            q = pd.Period(year=k[0], quarter=k[1], freq="Q")
            for n in range(1, 7):                                            # 1 = last quarter as the forecaster saw it, 2 = the quarter of the survey
                v = x[h[f"{s}{n}"]]
                if isinstance(v, (int, float)): out.append((f"spf.{s}", (q + n - 2).start_time, R[k], float(v), unit, n - 2))
    d = pd.DataFrame(out, columns=["series_id", "event_time", "day", "value", "unit", "quarters_ahead"])
    d = pit.make(d.assign(**days(d.day)).drop(columns="day"), kind="forecast", source="Philadelphia Fed", source_url=u, sha256=pit.sha(raw)); return pit.write(d, f"{OUT}/spf.parquet", late="drop")


def gdpnow():
    raw = get(A, timeout=180); w = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True); out = []
    r = list(w["TrackingArchives"].iter_rows(values_only=True)); c = [i for i, x in enumerate(r[0]) if x and re.match(r"GDP( Nowcast)?\*?$", str(x).strip())]
    if len(c) != 1: raise SystemExit(f"GDP column not clear: {[x for x in r[0] if x]}")
    for x in r[1:]:
        if isinstance(x[0], dt.datetime) and isinstance(x[1], dt.datetime) and isinstance(x[c[0]], (int, float)) and x[0] >= dt.datetime(2014, 7, 1): out.append((pd.Period(x[1], "Q").start_time, x[0], float(x[c[0]])))
    d = pd.DataFrame(out, columns=["event_time", "day", "value"]).drop_duplicates(["event_time", "day"], keep="last")
    d = pit.make(d.assign(**days(d.day)).drop(columns="day"), series_id="atlantafed.GDPNOW", unit="pct saar", kind="forecast", source="Atlanta Fed", source_url=A, sha256=pit.sha(raw)); return pit.write(d, f"{OUT}/gdpnow_archive.parquet", late="drop")


def register():
    seen = {}
    for term in ("bitcoin", '"digital asset"', '"digital assets"', '"crypto asset"', '"crypto assets"', '"virtual currency"', "cryptocurrency", "stablecoin"):
        q = [("per_page", 1000), ("order", "oldest"), ("conditions[term]", term), ("conditions[publication_date][lte]", "2025-06-30")] + [("fields[]", x) for x in ("document_number", "title", "type", "publication_date", "agency_names", "html_url", "action", "effective_on")]
        j = json.loads(get(F + "?" + urllib.parse.urlencode(q)))
        if j["count"] > 1000: raise SystemExit(f"{term}: more than one page")
        for x in j.get("results", []): seen.setdefault(x["document_number"], x | dict(terms=[]))["terms"].append(term.strip('"'))
    a = pd.DataFrame(seen.values()); a["agency"] = a.agency_names.map("; ".join); a["terms"] = a.terms.map(", ".join); day = pd.to_datetime(a.publication_date)
    # an issue is on the public site at 06:00 New York on its date; the day before it may already be on public inspection, so this is the cautious side
    d = pit.make(a.assign(series_id="fedreg." + a.type.str.replace(" ", "_"), event_time=pit.ny(day, "00:00") + pd.to_timedelta(np.arange(len(a)), "us"), release_time_utc=pit.ny(day, "06:00"), vintage=a.document_number, source_url=a.html_url, value=np.nan, sha256=a.title.fillna("").map(pit.sha))[
        ["series_id", "event_time", "release_time_utc", "vintage", "source_url", "value", "sha256", "title", "type", "action", "agency", "terms", "effective_on"]], unit="text", kind="text", source="Federal Register", stamp_quality="scheduled"); return pit.write(d, f"{OUT}/federal_register.parquet", late="drop")


def check():
    S, G, R = (pit.load(f"{OUT}/{n}.parquet") for n in ("spf", "gdpnow_archive", "federal_register")); o = {}
    # GDPNow: the archive against ALFRED's own copy, same quarter and same day
    a = pit.load(f"{OUT}/alfred_GDPNOW.parquet"); m = G.merge(a, on=["event_time", "vintage"], suffixes=("", "_a")); o["gdpnow_vs_alfred"] = dict(compared=len(m), differ=int(((m.value - m.value_a).abs() > .06).sum()), archive_rows=len(G), from_=str(G.release_time_utc.min())[:10])
    # forecast skill on the first published GDP figure
    f = pd.read_csv(f"{HERE}/first_releases.csv"); f["period"] = pd.to_datetime(f.period, utc=True).astype("datetime64[us, UTC]"); f["t"] = pd.to_datetime(f.release_time_utc, utc=True)
    o["releases_in_file"] = sorted(f.release.unique())
    g = f[f.release.str.contains("GDP")].sort_values("t").drop_duplicates("period"); g["last"] = g.first_value.shift(1); rows = []
    for x in g.itertuples():
        n = G[(G.event_time == x.period) & (G.available_time_utc < x.t)]; s = S[(S.available_time_utc < x.t)]; q = s[(s.series_id == "spf.RGDP")]; q = q[q.vintage == q.vintage.max()].set_index("event_time").value; prev = x.period - pd.DateOffset(months=3)
        rows.append((x.period, x.first_value, x.last, n.sort_values("available_time_utc").value.iloc[-1] if len(n) else np.nan, 100 * ((q[x.period] / q[prev]) ** 4 - 1) if x.period in q.index and prev in q.index else np.nan))
    e = pd.DataFrame(rows, columns=["q", "actual", "last", "gdpnow", "spf"]); e = e[(e.q.dt.year != 2020) & (e.q.dt.year != 2021)]
    for n in ("gdpnow", "spf"):
        z = e.dropna(subset=[n, "last"]); o[f"gdp_{n}"] = dict(events=len(z), first=str(z.q.min())[:10], miss=round(float((z[n] - z.actual).abs().mean()), 3), miss_repeating_last=round(float((z["last"] - z.actual).abs().mean()), 3))
    z = e.dropna(); o["gdp_same_quarters"] = dict(events=len(z), gdpnow=round(float((z.gdpnow - z.actual).abs().mean()), 3), spf=round(float((z.spf - z.actual).abs().mean()), 3))
    o["spf"] = dict(rows=len(S), surveys=int(S.vintage.nunique()), from_=str(S.release_time_utc.min())[:10], to=str(S.release_time_utc.max())[:10]); o["register"] = dict(rows=len(R), from_=str(R.release_time_utc.min())[:10], by_type=R.type.value_counts().to_dict(), sec=int(R.agency.str.contains("Securities").sum()), cftc=int(R.agency.str.contains("Commodity Futures").sum()), rules_and_proposals=int(R.type.isin(["Rule", "Proposed Rule"]).sum()))
    json.dump(o, open(f"{HERE}/sources2_check.json", "w"), indent=1); return o


if __name__ == "__main__":
    x = globals()[sys.argv[1]](); print(json.dumps(x, indent=1) if isinstance(x, dict) else (len(x), str(x.release_time_utc.min()), str(x.release_time_utc.max())))
