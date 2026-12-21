"""Verify Phase 1 ingested series: coverage, gaps, timestamps, cross-checks against independent series already in the store.
Run from the repo root: python3 research/phase1_data/verify.py  (prints JSON; no network)."""
import os, sys, json, math, datetime as dt
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "timemachine", "data"))
import pit
P = lambda s: dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
out = {}

def corr(a, b):
    n = len(a); ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)

def rets(rows, f="close"):
    d = {r["t"][:10]: r[f] for r in rows if r.get(f)}
    k = sorted(d); return {k[i]: math.log(d[k[i]] / d[k[i - 1]]) for i in range(1, len(k))}

def basic(n):
    s = pit.series(n); lag = Counter(str(P(r["available_at"]) - P(r["t"])) for r in s)
    return {"rows": len(s), "first": s[0]["t"], "last": s[-1]["t"], "available_minus_t": dict(lag.most_common(3)),
            "weekend_rows": sum(P(r["t"]).weekday() >= 5 for r in s)}

# S&P 500 vs SPY daily returns (overlap 2014+)
out["y_spx_lh"] = basic("y_spx_lh")
a, b = rets(pit.series("y_spx_lh")), rets(pit.series("y_spy"))
c = sorted(set(a) & set(b)); out["y_spx_lh"]["corr_with_SPY_daily"] = round(corr([a[k] for k in c], [b[k] for k in c]), 4)
out["y_spx_lh"]["dates_vs_SPY"] = {"common": len(c), "spx_only_2014on": len([k for k in a if k >= "2014-01-03" and k not in b and k < "2025-07-01"]),
                                   "spy_only_to_2025-06": len([k for k in b if k not in a and "2000" < k < "2025-07-01"])}
# DGS2 vs DGS10: level sanity and missing days
out["f_dgs2_lh"] = basic("f_dgs2_lh")
v = [r["value"] for r in pit.series("f_dgs2_lh") if r["t"] >= "2000"]; out["f_dgs2_lh"]["range_2000on"] = [min(v), max(v)]
d2 = {r["t"][:10]: r["value"] for r in pit.series("f_dgs2_lh")}; d10 = {r["t"][:10]: r["value"] for r in pit.series("f_dgs10")}
c = sorted(k for k in set(d2) & set(d10) if k < "2025-07-01")
out["f_dgs2_lh"]["corr_daily_change_with_DGS10"] = round(corr([d2[c[i]] - d2[c[i - 1]] for i in range(1, len(c))], [d10[c[i]] - d10[c[i - 1]] for i in range(1, len(c))]), 3)
out["f_dgs2_lh"]["inverted_on_2023-07-03"] = d2.get("2023-07-03", 0) > d10.get("2023-07-03", 9)
# Event dates
ev = json.load(open("research/intel/stage6/data/events.json"))
for n, cat in (("e_cpi_release", "INFL"), ("e_nfp_release", "NFP"), ("e_fomc_release", "FOMC")):
    s = pit.series(n); out[n] = basic(n)
    days = {r["t"][:10] for r in s}; kal = {e["date"] for e in ev if e["cat"] == cat and e["date"] < "2025-07-01"}
    out[n]["kalshi_dates_2022on"] = len(kal); out[n]["kalshi_missing"] = sorted(kal - days)
    out[n]["extra_vs_kalshi_2022-02-10on"] = sorted(d for d in days if d >= "2022-02-10" and d not in kal)
    out[n]["per_year"] = dict(sorted(Counter(r["t"][:4] for r in s).items()))
    out[n]["utc_times"] = dict(Counter(r["t"][11:16] for r in s).most_common(4))
    out[n]["available_equals_t"] = all(r["available_at"] == r["t"] for r in s)
    if "ref_month" in s[0]:
        m = [int(r["ref_month"]) for r in s]; out[n]["ref_months_unique"] = len(set(m)) == len(m)
        lag = [(P(r["t"]).date() - dt.date(int(r["ref_month"]) // 100, int(r["ref_month"]) % 100, 1)).days for r in s]
        out[n]["days_after_month_start"] = [min(lag), max(lag)]
# DVOL vs realised BTC vol (30d) : level correlation
out["d_btc_dvol_1d"] = basic("d_btc_dvol_1d")
dv = {r["t"][:10]: r["close"] for r in pit.series("d_btc_dvol_1d")}; br = rets(pit.series("y_btc")); k = sorted(br)
rv = {}
for i in range(30, len(k)):
    w = [br[k[j]] for j in range(i - 29, i + 1)]; rv[k[i]] = math.sqrt(sum(x * x for x in w) / 30 * 365) * 100
c = sorted(set(dv) & set(rv)); out["d_btc_dvol_1d"]["corr_with_trailing_30d_realised_vol"] = round(corr([dv[x] for x in c], [rv[x] for x in c]), 3)
ds = sorted(dv); out["d_btc_dvol_1d"]["missing_days"] = [ds[i] for i in range(1, len(ds)) if (dt.date.fromisoformat(ds[i]) - dt.date.fromisoformat(ds[i - 1])).days > 1][:10]
out["d_btc_dvol_1d"]["range"] = [min(dv.values()), max(dv.values())]
# Binance funding (Vision) vs old HF mirror; vs Kraken funding sign agreement
out["b_btc_funding_8h_v"] = basic("b_btc_funding_8h_v")
v = {r["t"]: r["funding_rate_8h"] for r in pit.series("b_btc_funding_8h_v")}; h = {r["t"]: r["funding_rate_8h"] for r in pit.series("b_btc_funding_8h")}
c = set(v) & set(h); out["b_btc_funding_8h_v"]["vs_HF_mirror"] = {"common": len(c), "max_abs_diff": max(abs(v[x] - h[x]) for x in c)}
ts = sorted(P(x) for x in v); out["b_btc_funding_8h_v"]["gaps_over_8h"] = sum((b - a) > dt.timedelta(hours=8, minutes=1) for a, b in zip(ts, ts[1:]))
# Binance OI
if os.path.exists(os.path.join(pit.STORE, "b_btc_oi_1d.csv.gz")):
    s = pit.series("b_btc_oi_1d"); out["b_btc_oi_1d"] = basic("b_btc_oi_1d")
    ds = [r["t"][:10] for r in s]; out["b_btc_oi_1d"]["missing_days"] = [ds[i] for i in range(1, len(ds)) if (dt.date.fromisoformat(ds[i]) - dt.date.fromisoformat(ds[i - 1])).days > 1]
    out["b_btc_oi_1d"]["last_record_before_23h"] = [r["t"][:10] for r in s if r["last_record_min"] < 23 * 60]
    ko = {r["t"][:10]: r["open_interest"] for r in pit.series("k_btc_oi_1d") if r.get("open_interest")}
    bo = {r["t"][:10]: r["open_interest_usd"] for r in s if r.get("open_interest_usd")}
    out["b_btc_oi_1d"]["days_with_zero_or_missing_oi"] = [r["t"][:10] for r in s if not r.get("open_interest_usd")]
    oi = [r["open_interest"] for r in s if r.get("open_interest")]; out["b_btc_oi_1d"]["oi_btc_range"] = [min(oi), max(oi)]
    k2 = sorted(set(ko) & set(bo))
    if len(k2) > 30:
        out["b_btc_oi_1d"]["corr_daily_change_with_kraken_oi"] = round(corr([math.log(bo[k2[i]] / bo[k2[i - 1]]) for i in range(1, len(k2))], [math.log(ko[k2[i]] / ko[k2[i - 1]]) for i in range(1, len(k2))]), 3)
# GPR
out["g_gpr_1d"] = basic("g_gpr_1d"); g = {r["t"][:10]: r["gprd"] for r in pit.series("g_gpr_1d")}
out["g_gpr_1d"]["spikes_check"] = {d: round(g.get(d, 0), 1) for d in ("2001-09-11", "2003-03-20", "2022-02-24", "2023-10-07")}
out["g_gpr_1d"]["median_2000on"] = sorted(x for k, x in g.items() if k >= "2000")[len([k for k in g if k >= "2000"]) // 2]
print(json.dumps(out, indent=1, default=str))
