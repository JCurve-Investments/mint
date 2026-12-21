#!/usr/bin/env python3
"""V3-U: unified strategy per asset, comparison metrics and trade diagnostics (research/v3/UNIFIED_PREREG.md).

Run: python3 research/v3/unified/u3.py  -> research/v3/unified/out/u3.json + console summary.
Development period only (sim.Data raises on the holdout). Components from other Phase 3 threads are read from
research/v3/unified/components.json (filled in only from each thread's own pre-registered verdict) and the forecast CSVs
it points to (research/v3/INTERFACE.md). A component that did not pass is scored but never traded.
"""
import os, sys, json, math, csv, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("research/timemachine", "research/v2/p1", "research/v2/p2"):
    sys.path.insert(0, os.path.join(ROOT, p))
import sim, engine, phase2  # noqa: E402
import common as C, shock as S  # noqa: E402
from statistics import NormalDist  # noqa: E402

OUT = os.path.join(HERE, "out")
SEED, REPS, BLOCK = 20261223, 2000, 20
TARGET = {"btc": 0.40, "gold": 0.12}
START = {"btc": "2014-09-18", "gold": "2014-01-01"}
HS = (1, 5, 21)
QS = (0.05, 0.25, 0.5, 0.75, 0.95)
N_TRIALS = 600  # project-wide configuration count lower bound used for the deflated Sharpe (prereg section 3)
ND = NormalDist()
phase2.SEED = SEED


# ---------------------------------------------------------------- helpers
def dev_mask(D):
    i0, i1 = phase2.window(D)
    m = np.zeros(len(D.days), bool)
    m[i0:i1] = True
    return m


def fwd_returns(D, h):
    """Executed h-session return for a position decided on each decision day (NaN if not fully known)."""
    idx = np.flatnonzero(D.decide)
    out = np.full(len(D.days), np.nan)
    r = D.ret_exec
    for m in range(len(idx) - h + 1):
        seg = r[idx[m:m + h]]
        if not np.isnan(seg).any():
            out[idx[m]] = float(np.prod(1 + seg) - 1)
    return out


def boot_alpha(y, x, seed):
    a = phase2.alpha_boot(y, x, seed)
    return {k: (float(v) if not isinstance(v, list) else [float(z) for z in v]) for k, v in a.items()}


def paired_boot(x, seed):
    p, m, ci = C.block_boot_p(x, BLOCK, seed=seed, nb=REPS)
    return dict(mean=m, ci90=ci, p_one_sided=p)


def deflated_sharpe(net, sr_var_daily, n_trials=N_TRIALS):
    """Bailey & Lopez de Prado (2014). net: daily returns. sr_var_daily: variance of daily Sharpe across trials."""
    x = np.asarray(net, float)
    T = len(x)
    sr = x.mean() / x.std() if x.std() > 0 else 0.0
    g = 0.5772156649
    sr0 = math.sqrt(sr_var_daily) * ((1 - g) * ND.inv_cdf(1 - 1 / n_trials) + g * ND.inv_cdf(1 - 1 / (n_trials * math.e)))
    z = (x - x.mean()) / x.std()
    sk, ku = float((z ** 3).mean()), float((z ** 4).mean())
    den = math.sqrt(max(1 - sk * sr + (ku - 1) / 4 * sr * sr, 1e-12))
    return dict(dsr=round(ND.cdf((sr - sr0) * math.sqrt(T - 1) / den), 4), sr_ann=round(sr * math.sqrt(365), 3),
                sr0_ann=round(sr0 * math.sqrt(365), 3), n_trials=n_trials)


def sortino(net):
    d = net[net < 0]
    dd = math.sqrt((d ** 2).sum() / len(net)) if len(d) else 0
    return round(net.mean() / dd * math.sqrt(365), 2) if dd else 0.0


# ---------------------------------------------------------------- components (other threads)
def load_components():
    f = os.path.join(HERE, "components.json")
    return json.load(open(f)) if os.path.exists(f) else {}


def read_forecasts(path, model, D):
    """{column: array aligned to D.days} for one model from an INTERFACE.md CSV."""
    ix = {d.isoformat(): i for i, d in enumerate(D.days)}
    cols = {}
    with open(os.path.join(ROOT, path)) as fh:
        for r in csv.DictReader(fh):
            if r.get("model") != model or r["date"] not in ix:
                continue
            i = ix[r["date"]]
            for k, v in r.items():
                if k in ("date", "model", "event_id") or v in ("", None):
                    continue
                cols.setdefault(k, np.full(len(D.days), np.nan))[i] = float(v)
    return cols


def range_har_panel(D, frozen=False):
    """V2-P1 range-based HAR (= V3-VOL B2_range_har) on the panel clock. frozen: OLS fitted once on outcomes known by
    2019-12-31, never refitted."""
    a = D.asset
    if not frozen:
        hmap, sess = phase2.v2_session_variance(a, ["V2"])
        return phase2.panel_vol(D, a, hmap, sess)
    days, r, pk = phase2.V.prices(a)
    y = np.abs(r)
    X = phase2.V.har_design(pk)
    Z = np.c_[np.ones(len(y)), X]
    cut = sim.DEV[0]
    tr = [s for s in range(len(y) - 1) if days[s + 1] < cut and np.isfinite(Z[s]).all() and np.isfinite(y[s + 1])]
    b = np.linalg.lstsq(Z[tr], y[np.array(tr) + 1], rcond=None)[0]
    f = np.full(len(y), np.nan)
    ok = np.isfinite(Z).all(1)
    f[1:][ok[:-1]] = (Z[:-1][ok[:-1]] @ b)
    hmap = {d: max(v, 1e-4) ** 2 * math.pi / 2 for d, v in zip(days, f) if np.isfinite(v)}
    return phase2.panel_vol(D, a, hmap, days)


def component(comp, asset, track, D, frozen=False):
    c = (comp.get(asset) or {}).get(track)
    if c and c.get("internal") == "range_har":
        return {"vol_1d": range_har_panel(D, frozen)}, c
    if not c or not c.get("file"):
        return None, c
    model = c["model"] + ("_frozen" if frozen else "")
    f = read_forecasts(c["file"], model, D)
    return (f or None), c


# ---------------------------------------------------------------- strategies
def base_signal(D):
    px = D.px
    if D.asset == "btc":
        return (np.nan_to_num(sim.mom(px, 30)) > 0).astype(float)
    return (np.nan_to_num(sim.sma(px, 50)) > np.nan_to_num(sim.sma(px, 200))).astype(float)


def ewma_vol(D):
    return sim.ewvol(D.ret_known, 20, D.cfg["ppy"])


def u3_positions(D, comp, frozen=False):
    """Mechanical combination (prereg section 2). Returns (w, notes)."""
    a, ppy = D.asset, D.cfg["ppy"]
    base = base_signal(D)
    notes = {}
    vol = ewma_vol(D)
    fv, cv = component(comp, a, "volatility", D, frozen)
    if fv is not None and cv.get("pass") and "vol_1d" in fv:
        vol = np.where(np.isfinite(fv["vol_1d"]), fv["vol_1d"], vol)
        notes["volatility"] = cv["model"]
    size = np.nan_to_num(np.clip(TARGET[a] / np.where(vol > 0, vol, np.nan), 0, 1))
    sig = base.copy()
    fd, cd = component(comp, a, "direction", D, frozen)
    if fd is not None and cd.get("pass"):
        h = int(cd.get("h", 5))
        p = fd.get(f"p_up_{h}")
        ab = fd.get(f"abstain_{h}", np.zeros(len(D.days)))
        c_rt = 2 * (D.cfg["fee"] + D.cfg["slip"])
        e_abs = vol / math.sqrt(ppy) * math.sqrt(h) * math.sqrt(2 / math.pi)
        k = c_rt / (2 * np.where(e_abs > 0, e_abs, np.nan))
        d = np.where(np.nan_to_num(ab) > 0, 0, np.where(p >= 0.5 + k, 1, np.where(p <= 0.5 - k, -1, 0)))
        d = np.nan_to_num(d)
        smin = -1.0 if cd.get("short_ok") else 0.0
        sig = np.clip(base + d, smin, 1)
        notes["direction"] = f"{cd['model']} h={h}"
    fm, cm = component(comp, a, "magnitude", D, frozen)
    if fm is not None and cm.get("pass"):
        h = int(cm.get("h", 5))
        B = 1.645 * TARGET[a] * math.sqrt(h / ppy)
        q05, q95 = fm.get(f"q05_{h}"), fm.get(f"q95_{h}")
        tail = np.where(sig >= 0, np.abs(q05), np.abs(q95))
        msize = np.clip(B / np.where(tail > 0, tail, np.nan), 0, 1)
        size = np.where(np.isfinite(msize), msize, size)
        notes["magnitude"] = f"{cm['model']} h={h}"
    return sig * size, notes


def ml_features(D, hvol):
    """Meta-label features (prereg section 2, f1..f10), all known at the 00:00 UTC decision of each panel day."""
    a, n, px = D.asset, len(D.days), D.px
    ev = vol_e = ewma_vol(D)
    F = {}
    F["f1_range_vs_ewma"] = np.log(np.where((hvol > 0) & (vol_e > 0), hvol / vol_e, np.nan))
    cal = sorted(C.event_days())
    nxt = np.zeros(n)
    j = 0
    for i, d in enumerate(D.days):  # schedules are published in advance
        while j < len(cal) and cal[j] <= d:
            j += 1
        nxt[i] = 1.0 if j < len(cal) and (cal[j] - d).days <= 7 else 0.0
    F["f2_release_next5"] = nxt
    # shock class of the latest event day, usable from panel day event+2 (DGS2 for day d is published on d+1 afternoon ET)
    cls_by_avail = {}
    for e in S.build_events(a):
        if e["cls"] in ("hawkish", "dovish", "riskoff", "growth"):  # 'unclassified' counts as no shock
            cls_by_avail[e["date"] + dt.timedelta(days=2)] = e["cls"]
    idx = np.flatnonzero(D.decide)
    pos = {i: m for m, i in enumerate(idx)}
    names = ("hawkish", "dovish", "riskoff", "growth")
    for nm in names:
        F[f"f_shock_{nm}"] = np.zeros(n)
    last, last_m = None, -99
    for i, d in enumerate(D.days):
        if d in cls_by_avail:
            last, last_m = cls_by_avail[d], int(np.searchsorted(idx, i, "right")) - 1
        m = pos.get(i)
        if last and m is not None and m - last_m < 5:
            F[f"f_shock_{last}"][i] = 1.0
    F["f7_mom_z"] = np.nan_to_num(sim.mom(px, 30)) / (vol_e * math.sqrt(30 / 365))
    hi = np.full(n, np.nan)
    for i in range(365, n):
        hi[i] = np.nanmax(px[i - 365:i + 1])
    F["f8_below_high"] = px / hi - 1
    if a == "btc":
        spy = D.macro["y_spy"]
        F["f9_spx_3m"] = spy / engine.lagged(spy, 91) - 1
    else:
        ry, dxy = D.macro["f_dfii10"], D.macro["y_dxy"]
        F["f9_ry_3m"] = ry - engine.lagged(ry, 91)
        F["f10_dxy_3m"] = dxy / engine.lagged(dxy, 91) - 1
    ids = list(F)
    return ids, np.column_stack([F[k] for k in ids])


def ml_positions(D, hvol, frozen=False, min_rows=400):
    """U3-ML: take the base trade only when the meta-label model says p(base trade pays over 21 sessions) >= 0.5."""
    a = D.asset
    ids, X = ml_features(D, hvol)
    base = base_signal(D)
    size = np.nan_to_num(sim.vol_scale(D, TARGET[a]))
    idx = np.flatnonzero(D.decide)
    L = D.cfg["lag"]
    c_rt = 2 * (D.cfg["fee"] + D.cfg["slip"])
    f21 = fwd_returns(D, 21)
    y = np.where(np.isnan(f21), np.nan, (f21 - c_rt > 0).astype(float))
    known = np.full(len(D.days), 10 ** 9)  # panel index at which the label is known: close of decision m+21+L
    for m in range(len(idx) - 21 - L):
        known[idx[m]] = idx[m + 21 + L]
    okX = np.isfinite(X).all(1)
    rows_all = np.flatnonzero(D.decide & (base > 0) & okX & np.isfinite(y))
    take = np.ones(len(D.days))
    prob = np.full(len(D.days), np.nan)
    cut = next(i for i, d in enumerate(D.days) if d >= sim.DEV[0])
    refits, w, mu, sd, last_key = [], None, None, None, None
    for i in idx:
        key = (D.days[i].year, D.days[i].month)
        if frozen:
            refit = w is None and i >= cut
            t_fit = cut
        else:
            refit = key != last_key
            t_fit = i
        if refit:
            last_key = key
            tr = rows_all[known[rows_all] <= t_fit]
            if len(tr) >= min_rows:
                mu, sd = X[tr].mean(0), X[tr].std(0)
                sd[sd == 0] = 1
                w = C.logistic_fit((X[tr] - mu) / sd, y[tr], C=1.0)
                refits.append(dict(date=str(D.days[i]), n=int(len(tr)), base_rate=round(float(y[tr].mean()), 3)))
        if frozen and i < cut:
            continue
        if w is not None and base[i] > 0 and okX[i]:
            prob[i] = float(C.logistic_predict(w, ((X[i] - mu) / sd)[None, :])[0])
            take[i] = 1.0 if prob[i] >= 0.5 else 0.0
    coef = dict(zip(["intercept"] + ids, [round(float(v), 3) for v in w])) if w is not None else None
    return base * take * size, dict(features=ids, refits=len(refits), first_refit=refits[0] if refits else None,
                                    last_refit=refits[-1] if refits else None, final_coef=coef, prob=prob)


# ---------------------------------------------------------------- metrics for the comparison table
def directional(D, calls, mask, seed):
    """calls: +1/-1 (0 = abstain). Hit rate vs sign of executed h-return, coverage, always-up hit on the same days."""
    out = {}
    for h in HS:
        f = fwd_returns(D, h)
        ok = mask & D.decide & np.isfinite(f) & (f != 0)
        cov = ok & (calls != 0)
        if cov.sum() < 20:
            out[h] = dict(n=int(cov.sum()))
            continue
        hit = (np.sign(f[cov]) == calls[cov]).astype(float)
        up = (f[cov] > 0).astype(float)
        out[h] = dict(n=int(cov.sum()), coverage_pct=round(100 * cov.sum() / ok.sum(), 1), hit_pct=round(100 * hit.mean(), 2),
                      always_up_same_days_pct=round(100 * up.mean(), 2), edge_vs_up=paired_boot(hit - up, seed + h))
    return out


def pinball(D, q, h, mask):
    f = fwd_returns(D, h)
    ok = mask & D.decide & np.isfinite(f)
    for k in q:
        ok &= np.isfinite(q[k])
    loss = np.zeros(ok.sum())
    for k in QS:
        u = f[ok] - q[k][ok]
        loss += np.maximum(k * u, (k - 1) * u)
    loss /= len(QS)
    cov = float(np.mean((f[ok] >= q[0.05][ok]) & (f[ok] <= q[0.95][ok])))
    return loss, ok, dict(n=int(ok.sum()), pinball=float(loss.mean()), cover90_pct=round(100 * cov, 1))


def ewma_quantiles(D, h):
    s = ewma_vol(D) / math.sqrt(D.cfg["ppy"]) * math.sqrt(h)
    return {k: s * ND.inv_cdf(k) for k in QS}


def qlike_series(D, vol_ann, mask):
    hvar = (vol_ann / math.sqrt(D.cfg["ppy"])) ** 2
    r = D.ret_exec
    ok = mask & D.decide & np.isfinite(hvar) & (hvar > 0) & np.isfinite(r)
    return np.log(hvar[ok]) + r[ok] ** 2 / hvar[ok], ok


# ---------------------------------------------------------------- trade diagnostics (prereg section 5)
def episodes(held, net, valid):
    out, cur = [], None
    for i in range(len(held)):
        on = abs(held[i]) > 1e-12
        if on and cur is None:
            cur = [i, 0.0]
        if cur is not None:
            cur[1] += net[i] if valid[i] else 0.0
        if not on and cur is not None:
            out.append(cur[1]); cur = None
    if cur is not None:
        out.append(cur[1])
    return np.array(out)


def diagnostics(D, w, res, mask, label):
    i0, i1 = phase2.window(D)
    yrs = (i1 - i0) / 365
    sl = slice(i0, i1)
    g, c, fu = res["gross"][sl].sum(), res["cost"][sl].sum(), res["fund"][sl].sum()
    out = dict(gross_pct_yr=round(g / yrs * 100, 2), cost_pct_yr=round(c / yrs * 100, 2), funding_pct_yr=round(fu / yrs * 100, 2),
               net_pct_yr=round((g - c - fu) / yrs * 100, 2), cost_share_of_gross_pct=round(100 * c / g, 1) if g > 0 else None)
    idx = np.flatnonzero(D.decide)
    wd = np.asarray(w, float)
    for k in (1, 2):  # entry timing: every change executed k decision days later
        sh = np.zeros_like(wd)
        sh[idx[k:]] = wd[idx[:-k]]
        r2 = sim.run(D, sh, band=0.1)
        out[f"delay{k}_value_pct_yr"] = round((res["net"][sl].sum() - r2["net"][sl].sum()) / yrs * 100, 2)
    held = res["held"]
    m_abs = float(np.abs(held[sl]).mean())
    rs = sim.run(D, np.sign(wd) * m_abs, band=0.1)
    out["sizing_value_pct_yr"] = round((res["net"][sl].sum() - rs["net"][sl].sum()) / yrs * 100, 2)
    fx = np.zeros_like(wd)  # fixed 21-session hold from each entry at the entry size
    m_i = {i: m for m, i in enumerate(idx)}
    prev = 0.0
    for i in idx:
        if abs(held[i]) > 1e-12 and abs(prev) <= 1e-12:
            m = m_i[i]
            for j in idx[m:m + 21]:
                fx[j] = held[i]
        prev = held[i]
    rf = sim.run(D, fx, band=0.0)
    out["exit_value_vs_fixed21_pct_yr"] = round((res["net"][sl].sum() - rf["net"][sl].sum()) / yrs * 100, 2)
    f21 = fwd_returns(D, 21)
    sig = ewma_vol(D) / math.sqrt(D.cfg["ppy"]) * math.sqrt(21)
    flat = mask & D.decide & (np.abs(held) <= 1e-12) & np.isfinite(f21)
    big_up = flat & (f21 > sig)
    out["missed_big_up_days"] = int(big_up.sum())
    out["flat_days"] = int(flat.sum())
    size = np.nan_to_num(sim.vol_scale(D, TARGET[D.asset]))
    orac = sim.run(D, size * (np.nan_to_num(f21) > 0), band=0.1)
    og = orac["gross"][sl].sum()
    out["oracle_capture_pct"] = round(100 * g / og, 1) if og > 0 else None
    ep = episodes(held[sl], res["net"][sl], res["valid"][sl])
    if len(ep):
        win, loss = ep[ep > 0], ep[ep <= 0]
        out.update(episodes=int(len(ep)), win_rate_pct=round(100 * len(win) / len(ep), 1),
                   avg_win_pct=round(100 * win.mean(), 2) if len(win) else None,
                   avg_loss_pct=round(100 * loss.mean(), 2) if len(loss) else None, worst_episode_pct=round(100 * ep.min(), 2))
    return out


# ---------------------------------------------------------------- main
def run_asset(asset, comp, stress=1.0):
    D = sim.Data(asset, start=START[asset])
    if stress != 1.0:
        D.cfg = dict(D.cfg, fee=D.cfg["fee"] * stress, slip=D.cfg["slip"] * stress, vol_slip=D.cfg["vol_slip"] * stress)
    mask = dev_mask(D)
    i0, i1 = phase2.window(D)
    hmap, sess = phase2.v2_session_variance(asset, ["V2"])
    hvol = phase2.panel_vol(D, asset, hmap, sess)
    W = {}
    W["C"] = (base_signal(D) * np.nan_to_num(sim.vol_scale(D, TARGET[asset])), "C: conventional base (EWMA sizing)")
    w_u3, notes = u3_positions(D, comp)
    W["U3"] = (w_u3, "U3: unified (passed components)")
    w_u3f, _ = u3_positions(D, comp, frozen=True)
    W["U3_frozen"] = (w_u3f, "U3 frozen components")
    w_ml, ml_info = ml_positions(D, hvol)
    W["U3ML"] = (w_ml, "U3-ML: meta-label on base (learning)")
    w_mlf, mlf_info = ml_positions(D, hvol, frozen=True)
    W["U3ML_frozen"] = (w_mlf, "U3-ML frozen at 2019-12-31")
    res = {k: sim.run(D, w, lab, band=0.1) for k, (w, lab) in W.items()}
    # Current MINT historical proxy: the published Time Machine learner + frozen twin, run exactly as published
    # (default sim.Data start), then re-simulated on this panel from its own target exposures, aligned by date.
    D0 = D if START[asset] == "2014-09-18" else sim.Data(asset)
    R = engine.simulate(asset, D=D0)
    if D0 is not D:
        j = {d: i for i, d in enumerate(D0.days)}
        align = lambda x: np.array([x[j[d]] if d in j else 0.0 for d in D.days])
        R = dict(R, w_l=align(R["w_l"]), w_f=align(R["w_f"]), s_l=np.array([R["s_l"][j[d]] if d in j else np.nan for d in D.days]))
    res["TM_learn"] = sim.run(D, R["w_l"], "Learning model", band=0.1)
    res["TM_frozen"] = sim.run(D, R["w_f"], "Frozen twin", band=0.1)
    W["TM_learn"], W["TM_frozen"] = (R["w_l"], "Current MINT (TM learner)"), (R["w_f"], "Current MINT frozen twin")
    for lab, r in sim.benchmarks(D).items():
        res["B: " + lab] = r
    carry = None
    if asset == "btc":
        import study
        try:
            carry = study.carry_btc(D, basis=True)[0]
        except Exception as e:  # noqa: BLE001
            print("carry skipped:", e)
    bh = res["B: Buy and hold"]["net"][i0:i1]
    met = {}
    for k, r in res.items():
        try:
            m = sim.metrics(D, r)
        except Exception:  # noqa: BLE001
            continue
        m["sortino"] = sortino(r["net"][i0:i1])
        met[k] = m
    expo_u = {k: float(np.abs(res[k]["held"][i0:i1]).mean()) for k in ("U3", "U3ML")}
    for k, e in expo_u.items():
        res[f"X_{k}"] = sim.run(D, np.ones(len(D.px)) * e, f"Exposure-matched hold ({k})")
        met[f"X_{k}"] = sim.metrics(D, res[f"X_{k}"])
    srs = [res[k]["net"][i0:i1].mean() / res[k]["net"][i0:i1].std() for k in res if res[k]["net"][i0:i1].std() > 0]
    sr_var = float(np.var(srs))
    for k in ("C", "U3", "U3ML", "TM_learn"):
        met[k]["deflated_sharpe"] = deflated_sharpe(res[k]["net"][i0:i1], sr_var)
    sd = SEED + (0 if asset == "btc" else 100)
    diff = lambda a, b, s: boot_alpha(res[a]["net"][i0:i1] - res[b]["net"][i0:i1], bh, s)
    same_u3 = bool(np.allclose(res["U3"]["held"], res["C"]["held"]))
    gates = dict(
        U1=dict(U3=None if same_u3 else diff("U3", "C", sd + 1), U3ML=diff("U3ML", "C", sd + 2)),
        U2={k: dict(sharpe=met[k]["sharpe"], sharpe_C=met["C"]["sharpe"], sharpe_exp_hold=met[f"X_{k}"]["sharpe"],
                    maxdd=met[k]["maxdd_pct"], maxdd_C=met["C"]["maxdd_pct"],
                    **{"pass": bool(met[k]["sharpe"] > met["C"]["sharpe"] and met[k]["sharpe"] > met[f"X_{k}"]["sharpe"]
                                    and met[k]["maxdd_pct"] >= met["C"]["maxdd_pct"])}) for k in ("U3", "U3ML")},
        U3g=dict(U3=None if same_u3 else diff("U3", "U3_frozen", sd + 3), U3ML=diff("U3ML", "U3ML_frozen", sd + 4)),
        context=dict(U3ML_vs_buyhold=boot_alpha(res["U3ML"]["net"][i0:i1], bh, sd + 5),
                     C_vs_buyhold=boot_alpha(res["C"]["net"][i0:i1], bh, sd + 6),
                     TM_learn_vs_frozen=diff("TM_learn", "TM_frozen", sd + 7),
                     C_vs_TM_learn=diff("C", "TM_learn", sd + 8)))
    for k in ("U3", "U3ML"):
        if gates["U3g"][k]:
            gates["U3g"][k]["pass"] = bool(gates["U3g"][k]["ci90"][0] > 0)
    # ---- comparison-table metrics (historical, dev)
    calls_cur = np.where(np.abs(R["s_l"]) >= engine.TH, np.sign(R["s_l"]), 0)
    calls = {"current_TM": calls_cur, "C": np.sign(W["C"][0]), "U3": np.sign(W["U3"][0]), "U3ML": np.sign(W["U3ML"][0])}
    fd, cd = component(comp, asset, "direction", D)
    if fd is not None:
        h = int(cd.get("h", 5))
        p = fd.get(f"p_up_{h}")
        ab = np.nan_to_num(fd.get(f"abstain_{h}", np.zeros(len(D.days))))
        calls["direction_component"] = np.where((ab > 0) | ~np.isfinite(p), 0, np.sign(np.nan_to_num(p) - 0.5))
    table = dict(direction={k: directional(D, v, mask, sd + 20) for k, v in calls.items()})
    mag = {}
    for h in (1, 5):
        lq, okq, mq = pinball(D, ewma_quantiles(D, h), h, mask)
        mag[f"current_ewma_normal_h{h}"] = mq
        fm, cm = component(comp, asset, "magnitude", D)
        if fm is not None and all(f"q{int(k * 100):02d}_{h}" in fm for k in QS):
            q = {k: fm[f"q{int(k * 100):02d}_{h}"] for k in QS}
            l2, ok2, m2 = pinball(D, q, h, mask)
            both = okq & ok2
            lq_b, _, _ = pinball(D, ewma_quantiles(D, h), h, both)
            l2_b, _, _ = pinball(D, q, h, both)
            m2["vs_current_same_days"] = dict(pct_reduction=round(100 * (1 - l2_b.mean() / lq_b.mean()), 2),
                                              diff=paired_boot(lq_b - l2_b, sd + 30))
            mag[f"component_h{h}"] = m2
    table["magnitude"] = mag
    vol = {}
    lq, okv = qlike_series(D, ewma_vol(D), mask)
    vol["current_ewma20"] = dict(n=int(okv.sum()), qlike=float(lq.mean()))
    lr, okr = qlike_series(D, hvol, mask)
    both = okv & okr
    a_, _ = qlike_series(D, ewma_vol(D), both)
    b_, _ = qlike_series(D, hvol, both)
    vol["range_har_v2"] = dict(n=int(both.sum()), qlike=float(b_.mean()), gain_vs_current=float(a_.mean() - b_.mean()),
                               diff=paired_boot(a_ - b_, sd + 40))
    fv, cv = component(comp, asset, "volatility", D)
    if fv is not None and "vol_1d" in fv:
        lc, okc = qlike_series(D, fv["vol_1d"], mask)
        both = okv & okc
        a_, _ = qlike_series(D, ewma_vol(D), both)
        c_, _ = qlike_series(D, fv["vol_1d"], both)
        vol["component"] = dict(model=cv["model"], n=int(both.sum()), qlike=float(c_.mean()),
                                gain_vs_current=float(a_.mean() - c_.mean()), diff=paired_boot(a_ - c_, sd + 41))
    table["volatility_1d"] = vol
    diag = {k: diagnostics(D, W[k][0], res[k], mask, W[k][1]) for k in ("C", "U3", "U3ML", "TM_learn", "TM_frozen")}
    yearly = {k: sim.by_year(D, res[k]) for k in ("C", "U3", "U3ML", "U3ML_frozen", "TM_learn", "B: Buy and hold")}
    ml_info.pop("prob", None); mlf_info.pop("prob", None)
    return dict(carry_benchmark=carry, components_used=notes, u3_equals_C=same_u3, metrics=met, gates=gates, table=table, diagnostics=diag,
                by_year=yearly, ml=dict(learning=ml_info, frozen=mlf_info))


def main():
    comp = load_components()
    out = {a: run_asset(a, comp) for a in ("btc", "gold")}
    # Holm across the U1 tests that exist (prereg section 3)
    ps = {f"{a} {k}": v["p_one_sided"] for a in out for k, v in out[a]["gates"]["U1"].items() if v}
    adj = C.holm(ps)
    for a in out:
        for k, v in out[a]["gates"]["U1"].items():
            if v:
                v["p_holm"] = adj[f"{a} {k}"]
                v["pass"] = bool(v["ci90"][0] > 0 and adj[f"{a} {k}"] < 0.05)
        cand = [k for k in ("U3", "U3ML") if out[a]["gates"]["U1"][k] and out[a]["gates"]["U1"][k]["pass"] and out[a]["gates"]["U2"][k]["pass"]]
        out[a]["holdout_candidate"] = max(cand, key=lambda k: out[a]["gates"]["U1"][k]["ci90"][0]) if cand else None
    for a in out:  # costs x2
        r2 = run_asset(a, comp, 2.0)
        out[a]["cost_x2"] = {k: r2["metrics"][k] for k in ("C", "U3", "U3ML", "TM_learn")}
        out[a]["cost_x2_U1"] = r2["gates"]["U1"]
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(prereg="research/v3/UNIFIED_PREREG.md (V3-U)", components=comp, results=out),
              open(os.path.join(OUT, "u3.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    for a in out:
        r = out[a]
        print(f"\n== {a}  components used: {r['components_used'] or 'none (U3 = C)'}  holdout candidate: {r['holdout_candidate']}")
        for k in ("C", "U3", "U3ML", "U3ML_frozen", "TM_learn", "TM_frozen", "B: Buy and hold", "X_U3ML"):
            m = r["metrics"][k]
            print(f"  {k:16s} total {m['total_pct']:8.1f}%  CAGR {m['cagr_pct']:6.1f}  Sharpe {m['sharpe']:5.2f}  maxDD {m['maxdd_pct']:6.1f}  expo {m['exposure']}")
        for g, v in r["gates"].items():
            print(f"  {g}: {json.dumps(v, default=str)[:400]}")


if __name__ == "__main__":
    main()
