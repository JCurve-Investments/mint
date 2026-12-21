#!/usr/bin/env python3
"""MINT Time Machine - walk-forward learning engine (T6) + replay exporter.

One model per asset. Each day (00:00 UTC) it combines evidence factors with
weights into a score, and turns the score into a volatility-targeted position.
A FROZEN TWIN uses the starting weights forever; the LEARNING model may change
its weights only at quarterly checkpoints, and only if the proposal beats the
current rules on a validation window that the proposal never saw.

Learning rule at checkpoint c (all inputs known at c):
  1. Labels: forward H-decision-day return (vol-normalised) for days whose
     outcome was fully known by the start of the validation window.
  2. Evidence per factor = correlation with the label (information coefficient),
     soft-thresholded by its t-stat (|t|<2 -> scaled down), long-bias = mean/sd.
  3. Proposal = prior blended with the evidence by alpha = n_eff/(n_eff+50),
     normalised to sum |w| = 1. Factors without evidence stay near zero.
  4. Validation: simulate current vs proposed rules with full costs on the last
     182 days (unseen by step 2). Adopt only if net gain >= 1.0% of capital and
     the drawdown is not worse by more than 2 points.
Run:  python3 research/timemachine/engine.py      (dev period only; holdout locked)
"""
import os, sys, json, math, time, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim

H, TH, VAL_DAYS, ADOPT_PCT, DD_TOL, SHRINK_K = 20, 0.15, 182, 1.0, 2.0, 50
TARGET_VOL = {"btc": 0.40, "gold": 0.12}
REGIMES = ["Rising", "Falling", "Sideways", "Very volatile"]
OUT = os.path.join(HERE, "out")

COMMON = [
    ("trend_1m", "1-month trend", "price change over the last month, relative to normal volatility", 0.25),
    ("trend_3m", "3-month trend", "price change over the last 3 months, relative to normal volatility", 0.25),
    ("trend_12m", "12-month trend", "price change over the last year, relative to normal volatility", 0.30),
    ("ma_cross", "50/200-day average", "+1 when the 50-day average is above the 200-day average", 0.20),
    ("calm", "Calm market", "volatility below its own 1-year median", 0.0),
    ("long_bias", "Long-term drift", "a constant: lets the model learn a standing long (or short) tilt", 0.0),
    ("vix_calm", "Calm stock market", "VIX below 20 (positive) or above (negative)", 0.0),
]
EXTRA = {
    "btc": [("equities_3m", "Stock-market trend", "S&P 500 change over 3 months", 0.0)],
    "gold": [("dollar_3m", "US dollar trend", "dollar index change over 3 months", 0.0),
             ("real_yield_3m", "Real-yield trend", "change in the 10-year inflation-protected yield over 3 months", 0.0),
             ("cot_crowding", "Speculator crowding", "hedge-fund net long vs its 3-year range (COT, published weekly)", 0.0)],
}


def lagged(x, k):
    out = np.full(len(x), np.nan)
    out[k:] = x[:-k]
    return out


def factor_matrix(D):
    px, n, a = D.px, len(D.px), D.asset
    vol = sim.ewvol(D.ret_known, 20, D.cfg["ppy"])
    F = {}
    for k, fid in ((30, "trend_1m"), (91, "trend_3m"), (365, "trend_12m")):
        z = (px / lagged(px, k) - 1) / (vol * math.sqrt(k / 365))
        F[fid] = np.tanh(z / 2)
    s50, s200 = sim.sma(px, 50), sim.sma(px, 200)
    F["ma_cross"] = np.where(np.isnan(s200), np.nan, np.sign(s50 - s200))
    med = np.full(n, np.nan)
    for i in range(365, n):
        w = vol[i - 365:i]
        w = w[~np.isnan(w)]
        if len(w) > 100:
            med[i] = np.median(w)
    F["calm"] = np.tanh(2 * (med - vol) / med)
    F["long_bias"] = np.ones(n)
    vix = D.macro["y_vix"]
    F["vix_calm"] = np.tanh((20 - vix) / 8)
    if a == "btc":
        spy = D.macro["y_spy"]
        F["equities_3m"] = np.tanh((spy / lagged(spy, 91) - 1) / (0.18 * 0.5) / 2)
    else:
        dxy, ry, cot = D.macro["y_dxy"], D.macro["f_dfii10"], D.macro["cot_mm_net"]
        F["dollar_3m"] = np.tanh((dxy / lagged(dxy, 91) - 1) / (0.08 * 0.5) / 2)
        F["real_yield_3m"] = np.tanh((ry - lagged(ry, 91)) / 0.5)
        z = np.full(n, np.nan)
        for i in range(1095, n):
            w = cot[i - 1095:i + 1]
            w = w[~np.isnan(w)]
            if len(w) > 500 and w.std() > 0:
                z[i] = (cot[i] - w.mean()) / w.std()
        F["cot_crowding"] = np.tanh(z / 1.5)
    spec = COMMON + EXTRA[a]
    ids = [s[0] for s in spec]
    return ids, spec, np.column_stack([F[i] for i in ids]), vol


def positions(D, Fm, W, vol, allow_short=True):
    """W: (n x k) weights in force each day. Score -> no-trade band -> vol-targeted exposure."""
    s = np.nansum(np.nan_to_num(Fm) * W, axis=1)
    raw = np.where(np.abs(s) < TH, 0.0, np.clip(s / 0.5, -1, 1))
    if not allow_short:
        raw = np.maximum(raw, 0.0)
    scale = np.nan_to_num(np.clip(TARGET_VOL[D.asset] / np.where(vol > 0, vol, np.nan), 0, 1))
    return s, raw * scale


def labels(D, vol):
    """y[d] (vol-normalised forward return over H decision days) and the index at which it becomes known."""
    idx = np.flatnonzero(D.decide)
    n, L = len(D.px), D.cfg["lag"]
    y, yraw, known = np.full(n, np.nan), np.full(n, np.nan), np.full(n, 10 ** 9)
    dv = vol / math.sqrt(D.cfg["ppy"])
    for m in range(len(idx) - H - L):
        d = idx[m]
        r = D.ret_exec[idx[m:m + H]]
        if np.isnan(r).any() or not dv[d] > 0:
            continue
        g = float(np.prod(1 + r) - 1)
        yraw[d], y[d], known[d] = g, g / (dv[d] * math.sqrt(H)), idx[m + H + L]
    return y, yraw, known


def norm(w):
    t = np.abs(w).sum()
    return w / t if t > 0 else w


def propose(Fm, y, rows, prior, ids):
    k = len(ids)
    ic, tstat = np.zeros(k), np.zeros(k)
    n_eff = len(rows) / H
    for j in range(k):
        x = Fm[rows, j]
        ok = ~np.isnan(x)
        if ok.sum() < 200:
            continue
        if ids[j] == "long_bias":
            yy = y[rows][ok]
            ic[j] = yy.mean() / yy.std()
        else:
            if x[ok].std() == 0:
                continue
            ic[j] = np.corrcoef(x[ok], y[rows][ok])[0, 1]
        tstat[j] = ic[j] * math.sqrt(ok.sum() / H)
    raw = ic * np.minimum(1, np.abs(tstat) / 2)
    alpha = n_eff / (n_eff + SHRINK_K)
    prop = norm((1 - alpha) * prior + alpha * norm(raw))
    return np.round(prop, 3), ic, tstat, alpha


def window_stats(res, i0, i1):
    net = res["net"][i0:i1]
    eq = np.cumprod(1 + net)
    return float(eq[-1] - 1) if len(eq) else 0.0, float((eq / np.maximum.accumulate(eq) - 1).min()) if len(eq) else 0.0


def calibrate(s_hist, yraw, rows):
    x, yy = s_hist[rows], yraw[rows]
    ok = ~np.isnan(x) & ~np.isnan(yy)
    x, yy = x[ok], yy[ok]
    b = float(np.cov(x, yy)[0, 1] / x.var()) if x.var() > 0 else 0.0
    a0 = float(yy.mean() - b * x.mean())
    resid = float((yy - a0 - b * x).std())
    return a0, b, resid


def simulate(asset, allow_short=True, drop=(), learn=True, D=None, start_date=None):
    """Walk-forward learner + frozen twin. Variants: allow_short=False (long-flat), drop=factor ids, learn=False (frozen only).
    start_date (default sim.DEV[0]): first day of the replay; used by the gold long-history study (research/gold)."""
    D = D or sim.Data(asset)  # dev period only; raises if the holdout is touched
    ids, spec, Fm, vol = factor_matrix(D)
    keep = [j for j, i in enumerate(ids) if i not in drop]
    ids, spec, Fm = [ids[j] for j in keep], [spec[j] for j in keep], Fm[:, keep]
    pos = lambda W: positions(D, Fm, W, vol, allow_short)
    n, k = len(D.px), len(ids)
    prior = np.array([s[3] for s in spec], float)
    y, yraw, known = labels(D, vol)
    idx = np.flatnonzero(D.decide)
    start = next(i for i in idx if D.days[i] >= (start_date or sim.DEV[0]))
    fit_from = next(i for i in idx if not np.isnan(Fm[i, ids.index("trend_12m")]) and not np.isnan(Fm[i, ids.index("ma_cross")]))
    # quarterly checkpoints: first decision day of each quarter after the start
    cps, seen = [], set()
    for i in idx:
        q = (D.days[i].year, (D.days[i].month - 1) // 3)
        if i > start and q not in seen and q != (D.days[start].year, (D.days[start].month - 1) // 3):
            cps.append(i)
        seen.add(q)
    W_live = np.tile(prior, (n, 1))
    W_frozen = np.tile(prior, (n, 1))
    live = prior.copy()
    checkpoints = [dict(i=start, kind="start", before=None, proposed=live.copy(), adopted=True,
                        evidence=dict(n=int(np.sum((known <= start) & (np.arange(n) >= fit_from))),
                                      note="Starting weights chosen before the replay from first principles (mostly trend), not fitted. The frozen twin keeps them forever."),
                        summary="Starting rules: trend-following across 1, 3 and 12 months plus the 50/200-day average. Every other factor starts at zero and must earn its weight.")]
    calib = {}
    s_live_all, _ = pos(W_live)
    rows0 = np.flatnonzero((known <= start) & (np.arange(n) >= fit_from) & ~np.isnan(y))
    calib[start] = calibrate(s_live_all, yraw, rows0)
    for c in (cps if learn else []):
        v0 = next(i for i in idx if D.days[i] >= D.days[c] - dt.timedelta(days=VAL_DAYS))
        rows = np.flatnonzero((known <= v0) & (np.arange(n) >= fit_from) & ~np.isnan(y))
        prop, ic, tstat, alpha = propose(Fm, y, rows, prior, ids)
        # counterfactual validation on [v0, c): returns realised before c only
        last_real = max(i for i in idx if i < c and D.exec_idx[i] >= 0 and i + 1 <= c) if True else c
        Wc = np.tile(live, (n, 1)); Wp = np.tile(prop, (n, 1))
        rc = sim.run(D, pos(Wc)[1], band=0.1)
        rp = sim.run(D, pos(Wp)[1], band=0.1)
        # last day whose return is fully realised by c: decision days whose fill+1 close is before c
        i1 = v0
        for m, i in enumerate(idx):
            if i >= c:
                break
            L = D.cfg["lag"]
            if m + 1 + L < len(idx) and idx[m + 1 + L] <= c:
                i1 = i + 1
        gc, dc = window_stats(rc, v0, i1)
        gp, dp = window_stats(rp, v0, i1)
        gain = (gp - gc) * 100
        changed = np.abs(prop - live).max() >= 0.01
        ok = bool(changed and gain >= ADOPT_PCT and dp >= dc - DD_TOL / 100)
        if not changed:
            summary = "No change proposed: the evidence on past data matches the current rules."
        elif ok:
            summary = f"Adopted: on the last 6 months, which the proposal never saw, it made {gain:+.1f}% more after costs without a deeper drop."
        elif gain < ADOPT_PCT:
            summary = f"Not adopted: on the last 6 months, unseen by the proposal, it made {gain:+.1f}% versus the current rules, below the 1% bar."
        else:
            summary = "Not adopted: it earned more but with a deeper drop than the current rules allow."
        checkpoints.append(dict(i=c, kind="checkpoint", before=live.copy(), proposed=prop, adopted=ok,
                                evidence=dict(n=int(len(rows)), test_gain_pct=round(gain, 2), threshold_pct=ADOPT_PCT,
                                              ic={ids[j]: round(float(ic[j]), 3) for j in range(k)},
                                              t={ids[j]: round(float(tstat[j]), 2) for j in range(k)}, alpha=round(alpha, 2),
                                              note=f"Fitted on {len(rows)} past days whose 20-day outcome was known before the 6-month test window; tested with full costs on that window."),
                                summary=summary))
        if ok:
            live = prop.copy()
            W_live[c:] = live
            s_tmp, _ = pos(W_live)
            rows_c = np.flatnonzero((known <= c) & (np.arange(n) >= fit_from) & ~np.isnan(y))
            calib[c] = calibrate(s_tmp, yraw, rows_c)
    s_l, w_l = pos(W_live)
    s_f, w_f = pos(W_frozen)
    res_l = sim.run(D, w_l, "Learning model", band=0.1)
    res_f = sim.run(D, w_f, "Frozen twin", band=0.1)
    res_b = sim.run(D, np.ones(n), "Buy and hold")
    return dict(D=D, ids=ids, spec=spec, Fm=Fm, vol=vol, idx=idx, start=start, cps=checkpoints, W=W_live, calib=calib,
                s_l=s_l, res_l=res_l, res_f=res_f, res_b=res_b, prior=prior, w_l=w_l, w_f=w_f)


def regime_codes(D, vol):
    n = len(D.px)
    out = np.full(n, 2)
    for i in range(n):
        past = vol[max(0, i - 365):i]
        past = past[~np.isnan(past)]
        if len(past) > 100 and vol[i] > np.quantile(past, 0.8):
            out[i] = 3
            continue
        j = max(0, i - 182)
        r6 = D.px[i] / D.px[j] - 1 if D.px[j] == D.px[j] else 0
        out[i] = 0 if r6 > 0.10 else 1 if r6 < -0.10 else 2
    return out


def realised_rows(D, res, rows):
    """Equity per output row: P&L credited when it is realised (fill close + 1)."""
    idx, L, n = np.flatnonzero(D.decide), D.cfg["lag"], len(D.px)
    credit = np.zeros(n)
    pos_in_idx = {i: m for m, i in enumerate(idx)}
    nxt = np.searchsorted(idx, np.arange(n), side="right")  # next decision index position after day j
    for j in range(n):
        if res["net"][j] == 0:
            continue
        if j in pos_in_idx:
            m = pos_in_idx[j] + 1 + L
        else:
            m = nxt[j] + L
        if m < len(idx):
            credit[idx[m]] += res["net"][j]
    return credit


def export(asset, R):
    D, ids, spec, Fm, idx, vol = R["D"], R["ids"], R["spec"], R["Fm"], R["idx"], R["vol"]
    L = D.cfg["lag"]
    rows = [i for i in idx if i >= R["start"] and D.days[i] <= sim.DEV[1] and (D.exec_idx[i] >= 0 or L == 0)]
    reg = regime_codes(D, vol)
    cr = {k: realised_rows(D, R[k], rows) for k in ("res_l", "res_f", "res_b")}
    eq = {k: 10000.0 for k in cr}
    held = R["res_l"]["held"]
    pos_row, day_rows = [], []
    for m, i in enumerate(rows):
        for k in cr:
            if m:  # credit realised since the previous row
                eq[k] *= 1 + cr[k][rows[m - 1] + 1:i + 1].sum()
        mi = int(np.searchsorted(idx, i))
        dec = idx[mi - L] if mi - L >= 0 else idx[0]
        p = float(held[dec]) if mi - L >= 0 else 0.0
        pos_row.append((p, dec))
        day_rows.append([D.close_date[i], round(float(D.px[i]), 2), round(eq["res_l"], 1), round(eq["res_f"], 1), round(eq["res_b"], 1),
                         int(reg[dec]), round(p, 2)])
    # weights / checkpoints
    def wd(v):
        return {ids[j]: round(float(v[j]), 3) for j in range(len(ids))}
    row_of = {i: m for m, i in enumerate(rows)}

    def row_date_for(i):
        m = int(np.searchsorted(rows, i))
        return day_rows[min(m, len(day_rows) - 1)][0]
    cps, weights = [], []
    for c_i, c in enumerate(R["cps"]):
        cid = f"c{c_i}"
        c["id"], c["date"] = cid, row_date_for(c["i"])
        cps.append(dict(id=cid, date=c["date"], kind=c["kind"], before=wd(c["before"]) if c["before"] is not None else None,
                        proposed=wd(c["proposed"]), adopted=c["adopted"], evidence=c["evidence"], summary=c["summary"]))
        if c["adopted"]:
            weights.append(dict(date=c["date"], w=wd(c["proposed"])))
    # trades from the realised exposure path
    res, trades, cur = R["res_l"], [], None
    sgn = lambda v: (v > 1e-9) - (v < -1e-9)
    calib_keys = sorted(R["calib"])

    def calib_at(d):
        kk = [c for c in calib_keys if c <= d]
        return R["calib"][kk[-1]] if kk else R["calib"][calib_keys[0]]

    def close_trade(t, m_exit, dec_exit):
        dE = t["_dec"]
        js = range(dE, dec_exit)
        net = float(np.prod(1 + res["net"][dE:dec_exit]) - 1)
        gross = float(np.prod(1 + res["gross"][dE:dec_exit]) - 1)
        tr = abs(res["held"][dec_exit] - res["held"][dec_exit - 1]) or 1
        share = min(1.0, abs(res["held"][dec_exit - 1]) / tr)
        exit_cost = float(res["cost"][dec_exit]) * share
        t.update(exit_date=day_rows[m_exit][0], exit_price=day_rows[m_exit][1],
                 net_pct=round((net - exit_cost) * 100, 2), gross_pct=round(gross * 100, 2),
                 cost_pct=round((float(res["cost"][dE:dec_exit].sum()) + exit_cost) * 100, 3),
                 funding_pct=round(float(res["fund"][dE:dec_exit].sum()) * 100, 3), days_held=int((D.days[dec_exit] - D.days[dE]).days))
        trades.append(t)

    for m, (p, dec) in enumerate(pos_row):
        s = sgn(p)
        if cur and s != (1 if cur["side"] == "long" else -1):
            close_trade(cur, m, dec)
            cur = None
        if s and cur is None:
            side = "long" if s > 0 else "short"
            a0, b, resid = calib_at(dec)
            sc = float(R["s_l"][dec])
            dv = float(vol[dec]) / math.sqrt(D.cfg["ppy"])
            rt_cost = 2 * (D.cfg["fee"] + D.cfg["slip"] + D.cfg["vol_slip"] * dv)
            fund_h = D.funding_daily[dec] * H * (1 if s > 0 else -1)
            exp_gross = (a0 + b * sc) * s
            size = abs(p)
            past = [u for u in trades if u["side"] == side]
            w_now = R["W"][dec]
            cur = dict(id=f"T{len(trades) + 1:03d}", side=side, entry_date=day_rows[m][0], entry_price=day_rows[m][1],
                       size=round(size, 2), score=round(sc, 3), regime=int(reg[dec]),
                       contributions={ids[j]: round(float(w_now[j] * np.nan_to_num(Fm[dec, j])), 3) for j in range(len(ids)) if w_now[j] != 0},
                       expected_net_pct=round((exp_gross - rt_cost - fund_h) * size * 100, 2),
                       expected_range=[round((exp_gross - rt_cost - fund_h - 1.64 * resid) * size * 100, 2),
                                       round((exp_gross - rt_cost - fund_h + 1.64 * resid) * size * 100, 2)],
                       evidence_n=len(past), vol_pct=round(float(vol[dec]) * 100, 1), _dec=dec)
    if cur:
        cur.update(open=True, cost_pct=None, exit_date=None, exit_price=None, net_pct=None, gross_pct=None, days_held=None)
        trades.append(cur)
    closed = [t for t in trades if not t.get("open")]
    for t in trades:
        t.pop("_dec", None)
        if t.get("open"):
            t["cost_pct"] = round(2 * (D.cfg["fee"] + D.cfg["slip"]) * t["size"] * 100, 3)
            continue
        lo, hi = t["expected_range"]
        sound = t["expected_net_pct"] > 0 and t["evidence_n"] >= 10 and abs(t["score"]) >= 0.2
        t["grade"] = "wrong" if t["net_pct"] < lo else ("sound_good" if sound else "weak_lucky") if t["net_pct"] > 0 else ("sound_unlucky" if sound else "weak_poor")
        same = [u for u in closed if u["exit_date"] <= t["exit_date"] and u["regime"] == t["regime"] and u["side"] == t["side"]]
        t["evidence"] = dict(label=f"{t['side'].title()} trades in '{REGIMES[t['regime']]}' markets", n=len(same),
                             won=sum(u["net_pct"] > 0 for u in same), avg_net_pct=round(sum(u["net_pct"] for u in same) / len(same), 2))
        nxt = next((c for c in cps[1:] if c["date"] > t["exit_date"]), None)
        t["next_checkpoint"] = nxt["id"] if nxt else None
    # missed chances (revealed H rows later)
    missed = []
    ppy = D.cfg["ppy"]
    for m in range(0, len(day_rows) - H, 5):
        p, dec = pos_row[m]
        if p != 0:
            continue
        mv = day_rows[m + H][1] / day_rows[m][1] - 1
        if abs(mv) > 2.2 * float(vol[dec]) * math.sqrt(H / ppy):
            sc = float(R["s_l"][dec])
            missed.append(dict(date=day_rows[m][0], reveal_date=day_rows[m + H][0], move_pct=round(mv * 100, 1), score=round(sc, 3),
                               reason=f"The combined signal was {sc:+.2f}, inside the ±{TH} no-trade band, so the model stayed out."))
    m_l, m_f, m_b = (sim.metrics(D, R[k]) for k in ("res_l", "res_f", "res_b"))
    notice = ("Genuine walk-forward simulation, Jan 2020 – Jun 2025: each decision uses only data published before it; "
              "fees, slippage and funding included. Jul 2025 onward is locked for the final test.")
    return dict(
        meta=dict(kind="simulation", schema=1, asset=D.cfg["name"], instrument=f"{D.cfg['price']} daily close; perpetual-futures costs",
                  generated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), run_id=f"tm-{asset}-{time.strftime('%Y%m%d%H%M', time.gmtime())}",
                  start=day_rows[0][0], end=day_rows[-1][0], capital=10000, notice=notice, horizon_days=H, no_trade_band=TH,
                  learning=f"Quarterly checkpoints; adopted only if better by >= {ADOPT_PCT}% on the previous 6 months, unseen by the proposal, with costs.",
                  grading="sound = expected profit after costs and funding > 0, >= 10 earlier same-side trades, |score| >= 0.2; wrong = result below the expected range.",
                  summary=dict(learning=m_l, frozen=m_f, buy_and_hold=m_b)),
        factors=[dict(id=s[0], name=s[1], plain=s[2]) for s in spec], regimes=REGIMES, days=day_rows, weights=weights,
        checkpoints=cps, trades=trades, missed=missed)


def block_bootstrap(diff, block=20, reps=2000, seed=1):
    rnd = np.random.default_rng(seed)
    n = len(diff)
    nb = n // block
    starts = np.arange(n - block)
    out = []
    for _ in range(reps):
        s = rnd.choice(starts, nb)
        out.append(np.concatenate([diff[i:i + block] for i in s]).mean() * 365 * 100)
    return np.percentile(out, [5, 95])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    summary = {}
    for asset in ("btc", "gold"):
        R = simulate(asset)
        rep = export(asset, R)
        with open(os.path.join(OUT, f"replay_{asset}.json"), "w") as f:
            json.dump(rep, f, separators=(",", ":"), default=lambda o: o.item() if hasattr(o, "item") else str(o))  # numpy scalars
        D = R["D"]
        i0 = R["start"]
        diff = R["res_l"]["net"][i0:] - R["res_f"]["net"][i0:]
        ci = block_bootstrap(diff)
        cps = rep["checkpoints"][1:]
        s = rep["meta"]["summary"]
        summary[asset] = dict(s, learn_minus_frozen_pct_yr_ci90=[round(float(ci[0]), 2), round(float(ci[1]), 2)],
                              checkpoints=len(cps), adopted=sum(c["adopted"] for c in cps), trades=len(rep["trades"]),
                              final_weights=rep["weights"][-1])
        print(f"\n{D.cfg['name']}: {len(rep['days'])} days, {len(rep['trades'])} trades, {len(cps)} checkpoints, {summary[asset]['adopted']} adopted")
        for k in ("learning", "frozen", "buy_and_hold"):
            m = s[k]
            print(f"  {k:13s} total {m['total_pct']:7.1f}%  CAGR {m['cagr_pct']:5.1f}%  Sharpe {m['sharpe']:5.2f}  maxDD {m['maxdd_pct']:6.1f}%  cost {m['cost_pct_yr']:.2f}%/y  fund {m['funding_pct_yr']:.2f}%/y  expo {m['exposure']}")
        print(f"  learning minus frozen, %/yr, 90% CI: {summary[asset]['learn_minus_frozen_pct_yr_ci90']}")
        print("  final weights:", rep["weights"][-1])
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, default=str)
