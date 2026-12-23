"""Arithmetic checks for the other suspected errors. Synthetic paths for main's paper engine (no live outcomes are read)."""
import json, math, os, sys, datetime as dt
import numpy as np
from lib import HERE, Setup, sim, u3, C
import types
for _m in ("feedparser", "requests", "bs4"):  # network libraries main imports but judge() never uses
    sys.modules.setdefault(_m, types.ModuleType(_m))
_c = sys.modules.pop("common"); sys.path.insert(0, os.environ.get("MINT_MAIN", "/home/user/mint")); import forecast, prices  # main, read-only (has its own common.py)
sys.modules["common"] = _c; sys.path.pop(0)
O = {}; R = lambda x, k=4: round(float(x), k)
# --- identity
rng = np.random.default_rng(0); r = rng.standard_t(3, 100000) * .05 + .01; p = (r > 0).mean(); W = r[r > 0].mean(); L = -r[r <= 0].mean()
O["identity_max_error"] = float(abs(r.mean() - ((2 * p - 1) * np.abs(r).mean() + 2 * p * (1 - p) * (W - L))))
for a in ("btc", "gold"):
    s = Setup(a); D = s.D; sl = slice(s.i0, s.i1); o = {}
    on = np.zeros(len(D.days), bool); on[sl] = True; on &= D.decide & (s.base > 0); q = np.flatnonzero(on & np.isfinite(s.p) & np.isfinite(s.f))
    # skill of p against the base rate known at the refit, 63-decision-day blocks (3 label lengths)
    rm = s.refit_map(); b0 = np.array([s.y[rm[i]].mean() for i in q]); g = (b0 - s.y[q]) ** 2 - (s.p[q] - s.y[q]) ** 2
    pv, m, ci = C.block_boot_p(g, 63, seed=1, nb=2000); o["brier_gain_vs_base_rate"] = dict(mean=R(m), ci90=[R(v) for v in ci], p=R(pv), n=len(q), independent=len(q) // 21)
    o["first_refit_rows"] = s.info["first_refit"] | dict(independent=s.info["first_refit"]["n"] // 21)
    # label (21-session hold) vs the trade actually taken (hold until the base rule flips)
    idx = s.idx; pos = {i: k for k, i in enumerate(idx)}; bi = s.base[idx] > 0; ri = D.ret_exec[idx]; flip = np.full(len(idx), len(idx)); nx = len(idx)
    for k in range(len(idx) - 1, -1, -1):
        if not bi[k]: nx = k
        flip[k] = nx
    hold = np.array([min(flip[pos[i]], len(idx)) - pos[i] for i in q]); tr = np.array([np.nanprod(1 + ri[pos[i]:min(flip[pos[i]], len(idx))]) - 1 for i in q]); yt = tr - s.c > 0
    o["label_vs_trade"] = dict(median_sessions_to_flip=R(np.median(hold), 1), flips_before_21=R((hold < 21).mean(), 3), label_win=R((s.y[q] == 1).mean(), 3), trade_win=R(yt.mean(), 3), same_sign=R(((s.y[q] == 1) == yt).mean(), 3),
        trade_W=R(tr[yt].mean()), trade_L=R(-tr[~yt].mean()), corr_p_trade=R(np.corrcoef(s.p[q], tr)[0, 1], 3))
    # funding left out of the label and the hurdle
    cf = np.r_[0, np.cumsum(D.funding_daily)]; f21 = np.array([cf[idx[min(pos[i] + 21, len(idx) - 1)]] - cf[i] for i in q]); y2 = s.f[q] - s.c - f21 > 0
    o["funding"] = dict(cost_c_pct=R(100 * s.c, 3), mean_funding_21_sessions_pct=R(100 * f21.mean(), 3), labels_that_flip_pct=R(100 * (y2 != (s.y[q] == 1)).mean(), 2))
    # annualisation / additivity / free rebalancing in sim.run
    res = s.run(s.base * s.size); n = res["net"][sl]; dd = D.decide[sl]; ns = np.add.reduceat(n, np.flatnonzero(dd));  # weekend funding goes to the preceding session
    h = res["held"][sl]; rr = np.nan_to_num(D.ret_exec[sl])
    o["annualisation"] = dict(sharpe_365_panel=R(n.mean() / n.std() * math.sqrt(365), 3), sharpe_per_session=R(ns.mean() / ns.std() * math.sqrt(len(ns) / (len(n) / 365)), 3))
    o["arith_vs_geometric_C"] = dict(arithmetic_pct_yr=R(n.mean() * 36500, 1), cagr_pct=sim.metrics(D, res)["cagr_pct"], arithmetic_BH=R(np.nanmean(rr) * 36500, 1))
    drift = np.abs(h * (1 - h) * rr / (1 + h * rr)); o["unpaid_rebalancing_pct_yr"] = R(100 * (drift * (D.cfg["fee"] + D.cfg["slip"])).sum() / (len(n) / 365), 3)
    o["min_nonzero_target_weight"] = R((s.base * s.size)[sl][(s.base * s.size)[sl] > 0].min(), 3)
    z = u3.TARGET[a] / math.sqrt(D.cfg["ppy"]); O[a] = o
# --- main paper engine: geometry on driftless random walks. 1-min steps, sigma_window = s, target T, stop max(T, s), cost c
def walk(Tm, n=20000, steps=720, seed=3):
    """T in units of sigma_window; returns P(target), P(stop), P(time), mean gross in sigma units, P(MINT HIT), P(MINT MISS)"""
    g = np.random.default_rng(seed); x = np.cumsum(g.standard_normal((n, steps)) / math.sqrt(steps), 1); S = max(Tm, 1.0)
    ft = np.where((x >= Tm).any(1), (x >= Tm).argmax(1), steps); fs = np.where((x <= -S).any(1), (x <= -S).argmax(1), steps)
    t, st = ft < fs, fs < ft; gross = np.where(t, Tm, np.where(st, -S, x[:, -1])); return t.mean(), st.mean(), 1 - t.mean() - st.mean(), gross.mean()
O["paper_geometry_no_edge"] = {f"target={k} sigma": dict(zip(("p_target", "p_stop", "p_time", "mean_gross_sigma"), [R(v, 3) for v in walk(k)])) for k in (.5, .75, 1, 1.5)}
c = .18; O["breakeven_p_at_hurdle"] = {f"T={k}x cost": dict(target_pct=R(k * c, 2), breakeven_p=R((k * c + c) / (2 * k * c), 3), ev_at_floor_0p55_pct=R(.55 * k * c - .45 * k * c - c, 3), ev_at_ride_floor_0p65_pct=R(.3 * k * c - c, 3)) for k in (3, 4, 5, 8, 10)}
O["target_multiple_needed"] = {f"p={v}": R(1 / (2 * v - 1), 2) for v in (.55, .65, .7)}
# --- main forecast.judge on coin-flip prices: what 'accuracy' does a no-skill forecast score?
g = np.random.default_rng(4); t0 = dt.datetime(2030, 1, 1, tzinfo=dt.timezone.utc); cnt = {}; sig = 2.8; H = 24
for _ in range(4000):
    pr = 100 * np.exp(np.r_[0, np.cumsum(g.standard_normal(H * 4) * sig / 100 / math.sqrt(96))]); pts = [((t0 + dt.timedelta(minutes=15 * k)).timestamp() * 1000, float(v)) for k, v in enumerate(pr)]
    thr, fl = forecast.threshold("Bitcoin", sig, sig); ev = dict(first_seen=t0.isoformat(), asset="Bitcoin", prediction=dict(direction="up", forecast=dict(window_hours=H, threshold=thr, floor=fl, low=1, high=4, mid=sig)))
    v = forecast.judge(ev, pts, t0 + dt.timedelta(hours=H + 1))["verdict"]; cnt[v] = cnt.get(v, 0) + 1
h, m, pa = cnt["hit"], cnt["miss"], cnt["partial"]
O["judge_on_coin_flips"] = dict(counts=cnt, score_shown_partial_as_right=forecast.score_of(h, pa, h + m + pa), hit_share_of_decided=R(h / (h + m), 3))
# --- user's example
p, W, L = .4375, .104, .0333; O["user_example"] = dict(correct_pct=R(100 * (p * W - (1 - p) * L), 2), shortcut_pct=R(100 * (2 * p - 1) * (p * W + (1 - p) * L), 2), breakeven_p=R(L / (W + L), 3))
json.dump(O, open(HERE + "/out/checks.json", "w"), indent=1); print(json.dumps(O, indent=1))
