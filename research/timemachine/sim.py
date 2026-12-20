#!/usr/bin/env python3
"""MINT Time Machine - daily walk-forward simulator and fixed benchmarks (T2).

Clock: one decision per day at 00:00 UTC, using only the point-in-time panel
(pit.panel) - i.e. data whose available_at <= that moment.

Execution (no look-ahead):
  * Bitcoin: the 00:00 UTC decision fills at the 00:00 UTC price (= the UTC daily
    close just published) plus slippage; the position earns day d's return.
  * Gold: US markets close ~2h before the decision, so filling at that close would
    trade at a stale price. The gold position decided on day d is therefore filled
    at the NEXT close and earns from close(d+1) to close(d+2) (one-day lag).
Costs: fee + slippage per unit of exposure traded, a volatility-scaled slippage
add-on, and perpetual-futures funding on the position (real Kraken hourly
funding where it exists, an assumed annual rate before). Assumptions are
recorded in every result.

Periods (fixed in research/v2/MINT_V2_REVIEW.md, never tuned):
  warm-up  data before 2020-01-01 (training only)
  dev      2020-01-01 .. 2025-06-30  (all design work happens here)
  holdout  2025-07-01 .. today        (locked: run_holdout=True only in T8)
"""
import os, sys, math, json, datetime as dt
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
import pit

DEV = (dt.date(2020, 1, 1), dt.date(2025, 6, 30))
HOLDOUT_START = dt.date(2025, 7, 1)

ASSETS = {
    "btc": dict(name="Bitcoin", price="y_btc", lag=0, fee=0.0005, slip=0.0003, vol_slip=0.02,
                funding="k_btc_funding_1h", funding_proxy="b_btc_funding_8h", funding_assumed=0.08, ppy=365),
    "gold": dict(name="Gold", price="y_gold_fut", lag=1, fee=0.0005, slip=0.0007, vol_slip=0.02,
                 funding="k_paxg_funding_1h", funding_assumed=0.05, ppy=252),
}
# funding_assumed: annual rate longs pay (shorts receive) before Kraken history begins (2025-12).
# BTC perps averaged well above the last year's 3.6% in 2020-2024; 8% is a middle assumption.
# vol_slip: extra slippage = vol_slip x daily volatility per unit traded (wider spreads in stress).


class Data:
    """Point-in-time daily arrays for one asset (plus the macro panel)."""

    def __init__(self, asset, start="2014-09-18", end=None, holdout=False):
        a = ASSETS[asset]
        self.asset, self.cfg = asset, a
        end = end or (dt.date.today().isoformat() if holdout else DEV[1].isoformat())
        if not holdout and dt.date.fromisoformat(end) >= HOLDOUT_START:
            raise ValueError("holdout is locked: pass holdout=True (T8 only)")
        macro = ["y_spy", "y_vix", "y_dxy", "y_tnx", "f_dfii10", "y_btc", "y_gold_fut"]
        fields = {n: "close" for n in macro}
        fields["f_dfii10"] = "value"
        days, p = pit.panel(sorted(set(macro + [a["price"]])), field=fields | {a["price"]: "close"}, start=start, end=end)
        _, cot = pit.panel(["c_gold_cot"], field={"c_gold_cot": "mm_long"}, start=start, end=end)
        _, cots = pit.panel(["c_gold_cot"], field={"c_gold_cot": "mm_short"}, start=start, end=end)
        _, coti = pit.panel(["c_gold_cot"], field={"c_gold_cot": "open_interest"}, start=start, end=end)
        self.days = days
        self.px = np.array([np.nan if v is None else v for v in p[a["price"]]], float)
        self.macro = {k: np.array([np.nan if v is None else v for v in p[k]], float) for k in macro}
        mm = [(l - s) / oi if None not in (l, s, oi) and oi else np.nan for l, s, oi in zip(cot["c_gold_cot"], cots["c_gold_cot"], coti["c_gold_cot"])]
        self.macro["cot_mm_net"] = np.array(mm, float)
        # close date behind each panel value, and decision days = days on which a NEW close became known
        _, ct = pit.panel([a["price"]], field={a["price"]: "close"}, start=start, end=end, stamp=True)
        self.close_date = ct[a["price"]]
        n = len(days)
        self.decide = np.array([i > 0 and self.close_date[i] is not None and self.close_date[i] != self.close_date[i - 1] for i in range(n)])
        D_idx = np.flatnonzero(self.decide)
        # known return on decision days (close-to-close), NaN otherwise
        self.ret_known = np.full(n, np.nan)
        self.ret_known[D_idx[1:]] = self.px[D_idx[1:]] / self.px[D_idx[:-1]] - 1
        # executed return credited to the position decided at decision day D[m]: from close D[m+L] to close D[m+1+L]
        L = a["lag"]
        self.ret_exec = np.full(n, np.nan)
        for m in range(len(D_idx) - 1 - L):
            self.ret_exec[D_idx[m]] = self.px[D_idx[m + 1 + L]] / self.px[D_idx[m + L]] - 1
        self.ret_exec[(~self.decide) & (np.arange(n) < (D_idx[-1 - L] if len(D_idx) > L else 0))] = 0.0
        self.exec_idx = np.full(n, -1)  # panel index of the close at which a decision at d is filled
        for m in range(len(D_idx) - L):
            self.exec_idx[D_idx[m]] = D_idx[m + L]
        self.funding_daily = self._funding(days, a)

    @staticmethod
    def _funding(days, a):
        out = np.full(len(days), a["funding_assumed"] / 365.0)  # charged every calendar day the position is held
        try:
            rows = pit.series(a["funding"])
        except FileNotFoundError:
            return out
        idx = {d.isoformat(): i for i, d in enumerate(days)}
        if a.get("funding_proxy"):  # Binance 8h funding (third-party mirror) where Kraken has no history
            px = {}
            for r in pit.series(a["funding_proxy"]):
                px.setdefault(r["t"][:10], []).append(r["funding_rate_8h"])
            for d, v in px.items():
                if d in idx and len(v) == 3:
                    out[idx[d]] = sum(v)
        agg = {}
        for r in rows:
            agg.setdefault(r["t"][:10], []).append(r["relative_funding_rate"])
        idx = {d.isoformat(): i for i, d in enumerate(days)}
        for d, v in agg.items():
            if d in idx and len(v) >= 20:
                out[idx[d]] = sum(v) * 24 / len(v)
        return out


def ewvol(r, hl=20, ppy=365):
    """Annualised EWMA volatility known at each day (uses returns up to and including that day's known return)."""
    lam = 0.5 ** (1 / hl)
    v, out = np.nan, np.full(len(r), np.nan)
    for i, x in enumerate(r):
        if np.isnan(x):
            out[i] = math.sqrt(v * ppy) if v == v else np.nan
            continue
        v = x * x if v != v else lam * v + (1 - lam) * x * x
        out[i] = math.sqrt(v * ppy)
    return out


def run(D, w, label="", band=0.0):
    """Simulate target exposures w[d] (decided at d, in [-1, 1]). Returns a result dict with daily arrays."""
    a, n = D.cfg, len(w)
    w = np.nan_to_num(np.asarray(w, float))
    held = np.zeros(n)
    for i in range(n):  # change only on decision days; no-trade band avoids paying costs for tiny changes
        prev = held[i - 1] if i else 0.0
        held[i] = w[i] if D.decide[i] and abs(w[i] - prev) > band else prev
    trade = np.abs(np.diff(np.r_[0.0, held]))
    dvol = ewvol(D.ret_known, 20, a["ppy"]) / math.sqrt(a["ppy"])
    cost = trade * (a["fee"] + a["slip"] + a["vol_slip"] * np.nan_to_num(dvol, nan=0.03))
    fund = held * D.funding_daily  # longs pay positive funding, shorts receive it
    gross = held * np.nan_to_num(D.ret_exec)
    net = gross - cost - fund
    valid = ~np.isnan(D.ret_exec)
    net[~valid] = 0.0
    eq = 10000 * np.cumprod(1 + net)
    return dict(label=label, held=held, gross=gross, cost=cost, fund=fund, net=net, equity=eq, valid=valid)


def metrics(D, res, period=DEV):
    i0 = next(i for i, d in enumerate(D.days) if d >= period[0])
    i1 = max(i for i, d in enumerate(D.days) if d <= period[1] and res["valid"][i])
    net = res["net"][i0:i1 + 1]
    eq = np.cumprod(1 + net)
    yrs = len(net) / 365
    dd = float((eq / np.maximum.accumulate(eq) - 1).min())
    sd = net.std() * math.sqrt(365)
    return dict(label=res["label"], start=str(D.days[i0]), end=str(D.days[i1]),
                total_pct=round((eq[-1] - 1) * 100, 1), cagr_pct=round((eq[-1] ** (1 / yrs) - 1) * 100, 1),
                vol_pct=round(sd * 100, 1), sharpe=round(net.mean() * 365 / sd, 2) if sd else 0.0,
                maxdd_pct=round(dd * 100, 1),
                cost_pct_yr=round(res["cost"][i0:i1 + 1].sum() / yrs * 100, 2),
                funding_pct_yr=round(res["fund"][i0:i1 + 1].sum() / yrs * 100, 2),
                exposure=round(float(np.abs(res["held"][i0:i1 + 1]).mean()), 2),
                turnover_yr=round(float(np.abs(np.diff(res["held"][i0 - 1:i1 + 1])).sum() / yrs), 1))


def by_year(D, res):
    out = {}
    for y in range(2020, 2026):
        p = (dt.date(y, 1, 1), min(dt.date(y, 12, 31), DEV[1]))
        out[y] = metrics(D, res, p)["total_pct"]
    return out


# ---------------------------------------------------------------- signals (all use known data only)
def mom(px, k):
    out = np.full(len(px), np.nan)
    out[k:] = px[k:] / px[:-k] - 1
    return out


def sma(x, k):
    c = np.cumsum(np.r_[0.0, np.nan_to_num(x)])
    out = np.full(len(x), np.nan)
    out[k - 1:] = (c[k:] - c[:-k]) / k
    return out


def vol_scale(D, target, hl=20, cap=1.0):
    v = ewvol(D.ret_known, hl, D.cfg["ppy"])
    return np.clip(target / np.where(v > 0, v, np.nan), 0, cap)


def benchmarks(D):
    px, a = D.px, D.asset
    target = 0.40 if a == "btc" else 0.12  # fixed a priori (roughly half BTC's and 80% of gold's long-run vol)
    vs = np.nan_to_num(vol_scale(D, target))
    ones = np.ones(len(px))
    out = {"Buy and hold": run(D, ones, "Buy and hold")}
    vt = run(D, vs, "Vol-targeted buy and hold", band=0.1)
    out[vt["label"]] = vt
    expo = float(np.abs(vt["held"]).mean())
    # Yardstick, not a tradable strategy: constant exposure equal to the vol-targeted average over the period (hindsight).
    out["Exposure-matched hold"] = run(D, ones * expo, "Exposure-matched hold")
    ma = np.where(sma(px, 50) > sma(px, 200), 1.0, 0.0)
    out["MA 50/200 long-flat"] = run(D, ma, "MA 50/200 long-flat")
    for k, lab in ((30, "1m"), (91, "3m"), (365, "12m")):
        s = np.sign(np.nan_to_num(mom(px, k)))
        out[f"TSMOM {lab} long-short, vol-targeted"] = run(D, s * vs, f"TSMOM {lab} long-short, vol-targeted", band=0.1)
        out[f"TSMOM {lab} long-flat, vol-targeted"] = run(D, np.maximum(s, 0) * vs, f"TSMOM {lab} long-flat, vol-targeted", band=0.1)
    combo = np.sign(np.nan_to_num(mom(px, 30))) + np.sign(np.nan_to_num(mom(px, 91))) + np.sign(np.nan_to_num(mom(px, 365)))
    out["TSMOM blend 1/3/12m, vol-targeted"] = run(D, combo / 3 * vs, "TSMOM blend 1/3/12m, vol-targeted", band=0.1)
    return out


def report(asset, stress=1.0):
    D = Data(asset)
    if stress != 1.0:
        D.cfg = dict(D.cfg, fee=D.cfg["fee"] * stress, slip=D.cfg["slip"] * stress, vol_slip=D.cfg["vol_slip"] * stress)
    rows = []
    for lab, res in benchmarks(D).items():
        m = metrics(D, res)
        m["by_year"] = by_year(D, res)
        rows.append(m)
    return rows


if __name__ == "__main__":
    out = {}
    for asset in ("btc", "gold"):
        for s in (1.0, 2.0):
            rows = report(asset, s)
            out[f"{asset}_cost_x{int(s)}"] = rows
            print(f"\n{ASSETS[asset]['name']} - dev 2020-01..2025-06, costs x{int(s)}")
            print(f"{'strategy':40s} {'total%':>8s} {'CAGR%':>6s} {'Sharpe':>6s} {'maxDD%':>7s} {'cost%/y':>7s} {'fund%/y':>7s} {'expo':>5s} {'turn/y':>6s}")
            for m in rows:
                print(f"{m['label']:40s} {m['total_pct']:8.1f} {m['cagr_pct']:6.1f} {m['sharpe']:6.2f} {m['maxdd_pct']:7.1f} {m['cost_pct_yr']:7.2f} {m['funding_pct_yr']:7.2f} {m['exposure']:5.2f} {m['turnover_yr']:6.1f}")
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "benchmarks_dev.json"), "w"), indent=1)
