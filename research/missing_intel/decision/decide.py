#!/usr/bin/env python3
"""MI-1 Track E: distributional decision layer (D), learning (L) and frozen (F) twins, and simple alternatives.
Development data only: sim.Data raises on the holdout. Everything used at panel day i is known at i.
  python3 decide.py priors   -> frozen parameters from data known before 2020-01-01 only (no development outcome)
Evaluation lives in evaluate.py."""
import os, sys, math, json, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("research/timemachine", "research/timemachine/data", "research/v2/p1", "research/v2/p2", "research/v3/unified"):
    sys.path.insert(0, os.path.join(ROOT, p))
import sim, pit, u3  # noqa: E402

H = 5                         # sessions in the predictive distribution
SR0, TAU = 0.30, 0.30         # prior annual Sharpe of a risky asset and its standard deviation (= 11.1 years of data)
MARGIN = 0.5                  # share of notional kept as collateral that earns no interest
N_CAP = 63                    # longest amortisation horizon for a trade (sessions)
GRID = np.round(np.arange(0, 1.0001, 0.05), 2)
MIN_TRADE = 0.10              # same as C's no-trade band
ES_K = 2.0627                 # 5% expected shortfall of a standard normal
HLS = (10, 20, 40, 80)        # volatility experts (EWMA half-lives, sessions)
VOL_DECAY = 126               # half-life (sessions) of the volatility experts' score memory
SHAPE_DECAY = 1095            # half-life (days) of the weight on past standardised outcomes
NQ = 200                      # points representing the predictive shape
MIN_STATE = 250
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(5)
GH_W = GH_W / GH_W.sum()
CUT = sim.DEV[0]


def load(asset, stress=1.0):
    D = sim.Data(asset, start=u3.START[asset])
    if stress != 1.0:
        D.cfg = dict(D.cfg, **{k: D.cfg[k] * stress for k in ("fee", "slip", "vol_slip")})
    _, p = pit.panel(["y_irx"], field={"y_irx": "close"}, start=u3.START[asset], end=sim.DEV[1].isoformat())
    rf = np.array([np.nan if v is None else v / 100 for v in p["y_irx"]], float)
    D.rf = np.nan_to_num(rf)
    return D


def known_idx(D, h):
    """Panel index at which the h-session outcome of a decision becomes known (includes gold's one-session lag)."""
    idx, L = np.flatnonzero(D.decide), D.cfg["lag"]
    out = np.full(len(D.days), 10 ** 9)
    if len(idx) > h + L:
        out[idx[:-(h + L)]] = idx[h + L:]
    return out


# ------------------------------------------------------------------ frozen direction premium (pre-2020 data only)
def _state_stats(on, r, ppy):
    """annualised Sharpe and years in each trend state; mean remaining run length (sessions)."""
    out = {}
    for s in (1, 0):
        x = r[(on == s) & np.isfinite(r)]
        out[s] = dict(sr=float(x.mean() / x.std() * math.sqrt(ppy)), years=len(x) / ppy)
    rem = np.zeros(len(on)); run = 0
    for i in range(len(on) - 2, -1, -1):
        run = run + 1 if on[i + 1] == on[i] else 0
        rem[i] = run
    for s in (1, 0):
        out[s]["remain"] = float(rem[on == s].mean() + 1)
    return out


def premium(asset, D=None):
    ppy = sim.ASSETS[asset]["ppy"]
    if asset == "btc":
        D = D or load("btc")
        cut = next(i for i, d in enumerate(D.days) if d >= CUT)
        ix = np.flatnonzero(D.decide & (np.arange(len(D.days)) >= 31) & (known_idx(D, 1) <= cut))
        on, r = u3.base_signal(D)[ix].astype(int), D.ret_exec[ix]
    else:  # long history 2000-08..2019-12, same rule and the same one-session fill lag
        px = np.array([x["close"] for x in pit.series("y_gold_fut_lh") if x["t"][:10] < CUT.isoformat() and x["close"]], float)
        s = (sim.sma(px, 50) > sim.sma(px, 200)).astype(int)
        ret = px[1:] / px[:-1] - 1
        m = np.arange(199, len(px) - 2)
        on, r = s[m], ret[m + 1]
    st = _state_stats(on, r, ppy)
    k = 1 / TAU ** 2
    pooled = float(np.mean(r) / np.std(r) * math.sqrt(ppy)); T = len(r) / ppy
    P = {}
    for s_ in (1, 0):
        q = st[s_]
        P[s_] = dict(raw=q["sr"], years=q["years"], post=(SR0 * k + q["sr"] * q["years"]) / (k + q["years"]),
                     sd=1 / math.sqrt(k + q["years"]), N=min(q["remain"], N_CAP))
    P["pooled"] = dict(raw=pooled, years=T, post=(SR0 * k + pooled * T) / (k + T), sd=1 / math.sqrt(k + T))
    return P


# ------------------------------------------------------------------ risk model: volatility experts + outcome shape
def risk_model(D, learn, ewma20_only=False):
    """Per decision day: annual volatility and two (off, on) sorted shape vectors of NQ standardised, zero-mean outcomes.
    learn=False: expert weights and shapes stop updating at the first development day."""
    n, ppy = len(D.days), D.cfg["ppy"]
    idx = np.flatnonzero(D.decide)
    V = np.column_stack([sim.ewvol(D.ret_known, h, ppy) for h in HLS]) ** 2 / ppy
    cut = next(i for i, d in enumerate(D.days) if d >= CUT)
    lam = 0.5 ** (1 / VOL_DECAY)
    score, W = np.zeros(len(HLS)), np.full((n, len(HLS)), 1 / len(HLS))
    w = W[0].copy()
    for a, i in zip(idx[:-1], idx[1:]):       # return known at i scores the forecast made at a
        if (learn or i <= cut) and np.isfinite(D.ret_known[i]) and np.isfinite(V[a]).all() and (V[a] > 0).all() and a > idx[60]:
            score = lam * score + 0.5 * (np.log(V[a]) + D.ret_known[i] ** 2 / V[a])
            e = np.exp(-(score - score.min())); w = e / e.sum()
        W[i] = w
    if ewma20_only:
        W[:] = 0; W[:, HLS.index(20)] = 1
    vol = np.sqrt(np.nansum(W * V, 1) * ppy)
    vol[~np.isfinite(V).all(1)] = np.nan
    f = u3.fwd_returns(D, H)
    kn = known_idx(D, H)
    z = f / (vol * math.sqrt(H / ppy))
    base = u3.base_signal(D).astype(int)
    ok = D.decide & np.isfinite(z)
    ok[:idx[60]] = False
    ordn = np.array([d.toordinal() for d in D.days])
    qs = (np.arange(NQ) + 0.5) / NQ
    shapes, cur, last = {}, None, None
    S = np.full((n, 2, NQ), np.nan)
    for i in idx:
        key = (D.days[i].year, D.days[i].month)
        if i >= cut and (cur is None or (learn and key != last)):
            last, cur = key, np.zeros((2, NQ))
            rows = np.flatnonzero(ok & (kn <= i))
            for s in (0, 1):
                r = rows[base[rows] == s]
                r = r if len(r) >= MIN_STATE else rows
                wt = 0.5 ** ((ordn[i] - ordn[r]) / SHAPE_DECAY)
                o = np.argsort(z[r]); c = np.cumsum(wt[o]); c = (c - 0.5 * wt[o]) / c[-1]
                v = np.interp(qs, c, z[r][o])
                cur[s] = v - v.mean()
        if cur is not None:
            S[i] = cur
    return dict(vol=vol, W=W, shape=S, z=z, known=kn, fwd=f, base=base, cut=cut)


def predictive(D, M, i, P, o):
    """Weighted scenario set (5 premium nodes x NQ shape points) of the H-session return at decision day i."""
    s = int(M["base"][i]); ppy = D.cfg["ppy"]
    q = P["pooled"] if o.get("no_state") else P[s]
    m = q["raw"] if o.get("no_shrink") else q["post"]
    sd = 0.0 if o.get("no_mean_unc") else q["sd"]
    if o.get("premium_path") is not None:
        m, sd = o["premium_path"][i, s], o["premium_sd"][i, s]
    vol = M["vol"][i]
    shp = o["normal"] if o.get("normal") is not None else M["shape"][i, s]
    mu = (m + sd * GH_X) * vol * H / ppy
    R = np.maximum(mu[:, None] + vol * math.sqrt(H / ppy) * shp[None, :], -0.95)
    return R, GH_W[:, None] / NQ, s


def decide(D, M, P, asset, **o):
    """Six-action decision. Returns target exposure and a per-day log of the best score in each action class."""
    n, ppy, a = len(D.days), D.cfg["ppy"], D.cfg
    f7 = np.full(n, a["funding_assumed"] / 365); cs = np.cumsum(np.r_[0, D.funding_daily])
    f7[7:] = (cs[7:-1] - cs[:-8]) / 7          # mean funding of the seven days before the decision
    cal = 365 / ppy * H                        # calendar days in H sessions
    es_budget = ES_K * u3.TARGET[asset] * math.sqrt(H / ppy)
    if o.get("normal"):
        qs = (np.arange(NQ) + 0.5) / NQ
        o["normal"] = np.array([u3.ND.inv_cdf(x) for x in qs])
    else:
        o["normal"] = None
    margin = o.get("margin", MARGIN)
    w = np.zeros(n); log = {}
    for i in range(n):
        prev = w[i - 1] if i else 0.0
        w[i] = prev
        if not D.decide[i] or i < M["cut"] or not np.isfinite(M["vol"][i]):
            continue
        R, pw, s = predictive(D, M, i, P, o)
        rf = 0.0 if o.get("no_rf") else D.rf[i] / 365 * cal
        fund = f7[i] * cal
        g = GRID
        wealth = 1 + g[:, None, None] * (R - fund)[None] + (rf * (1 - margin * g))[:, None, None]
        G = (np.log(np.maximum(wealth, 1e-3)) * pw).sum((1, 2))
        N = P[s]["N"]
        c1 = a["fee"] + a["slip"] + a["vol_slip"] * M["vol"][i] / math.sqrt(ppy)
        cost = 0.0 if o.get("no_cost") else c1 * np.abs(g - prev)
        U = G * N / H - cost
        flat = R.ravel(); wt = np.broadcast_to(pw, R.shape).ravel(); od = np.argsort(flat)
        cw = np.cumsum(wt[od]); m5 = np.minimum(cw, 0.05) - np.minimum(cw - wt[od], 0.05)
        es = -float((flat[od] * m5).sum() / 0.05)
        cap = 1.0 if o.get("no_cvar") else min(1.0, es_budget / es if es > 0 else 1.0)
        ok = g <= cap + 1e-9
        if not o.get("no_cost"):
            ok &= (np.abs(g - prev) >= MIN_TRADE - 1e-9) | (g == 0)
        ok |= (np.abs(g - prev) < 1e-9) & (g <= cap + MIN_TRADE)
        Uf = np.where(ok, U, -np.inf)
        b = int(np.argmax(Uf))
        w[i] = g[b]
        act = {}
        for nm, msk in (("enter", (prev == 0) & (g > 0)), ("increase", (prev > 0) & (g > prev + 1e-9)),
                        ("maintain", (prev > 0) & (np.abs(g - prev) < 1e-9)), ("reduce", (g > 0) & (g < prev - 1e-9)),
                        ("exit", (prev > 0) & (g == 0)), ("cash", (prev == 0) & (g == 0))):
            if (msk & ok).any():
                act[nm] = float(Uf[msk].max())
        log[i] = dict(scores=act, cap=cap, es=es, mu_h=float((R * pw).sum()), p_up=float(((R > fund) * pw).sum()),
                      hurdle=fund + margin * rf, U_star=float(Uf[b]), cost=float(np.max(c1 * abs(g[b] - prev))))
    return w, log


def action_counts(D, held, i0, i1):
    c = dict(enter=0, increase=0, maintain=0, reduce=0, exit=0, cash=0)
    for i in range(i0, i1):
        if not D.decide[i]:
            continue
        p, x = held[i - 1], held[i]
        k = ("cash" if x < 1e-9 else "enter") if p < 1e-9 else "exit" if x < 1e-9 else \
            "maintain" if abs(x - p) < 1e-9 else "increase" if x > p else "reduce"
        c[k] += 1
    return c


# ------------------------------------------------------------------ alternatives (one configuration each)
def alternatives(D, M, P, asset):
    n, ppy, T = len(D.days), D.cfg["ppy"], u3.TARGET[asset]
    base, idx = M["base"].astype(float), np.flatnonzero(D.decide)
    size = np.nan_to_num(sim.vol_scale(D, T))
    out = {"C": base * size, "VTH": size}
    # probability threshold: long only when P(H-session return > funding) >= 0.5 under the same predictive distribution
    _, lg = decide(D, M, P, asset)
    pu = np.array([lg[i]["p_up"] if i in lg else np.nan for i in range(n)])
    out["PTHRESH"] = ffill(np.where(D.decide, (pu >= 0.5) * size, np.nan))
    # regime rule: half size when volatility is above its trailing one-year median
    ev = u3.ewma_vol(D)
    med = np.array([np.nanmedian(ev[max(0, j - 365):j + 1]) if np.isfinite(ev[max(0, j - 365):j + 1]).any() else np.nan for j in range(n)])
    out["REGIME"] = base * size * np.where(ev > med, 0.5, 1.0)
    # online expert mixture: weights proportional to each expert's own known wealth (cash, vol-targeted hold, C)
    E = {"cash": np.zeros(n), "VTH": size, "C": out["C"]}
    kn1 = known_idx(D, 1)
    lw = {k: np.zeros(n) for k in E}
    for k in E:
        r = np.log1p(sim.run(D, E[k], band=0.1)["net"])
        add = np.zeros(n)
        for j in idx:
            if kn1[j] < n:
                add[kn1[j]] += r[j]
        lw[k] = np.cumsum(add) - np.cumsum(add)[M["cut"]]
        lw[k][:M["cut"]] = 0
    LW = np.column_stack([lw[k] for k in E]); A = np.exp(LW - LW.max(1, keepdims=True)); A /= A.sum(1, keepdims=True)
    out["HEDGE"] = (A * np.column_stack([E[k] for k in E])).sum(1)
    # adaptive conformal: size so that the 5% quantile, recalibrated online, equals the target-volatility quantile
    q, alpha, sc = np.full(n, np.nan), 0.05, []
    pend = {}
    ew = ev / math.sqrt(ppy) * math.sqrt(H)
    zz = M["fwd"] / np.where(ew > 0, ew, np.nan)
    by_known = {}
    for j in idx:
        if M["known"][j] < n and np.isfinite(zz[j]):
            by_known.setdefault(M["known"][j], []).append(j)
    for i in idx:
        for j in by_known.get(i, []):
            sc.append(zz[j])
            if j in pend:
                alpha = float(np.clip(alpha + 0.01 * (0.05 - (zz[j] < pend[j])), 0.005, 0.2))
        if len(sc) > 250:
            pend[i] = q[i] = float(np.quantile(sc[-750:], alpha))
    bud = 1.645 * T * math.sqrt(H / ppy)
    with np.errstate(all="ignore"):
        out["CONFORMAL"] = base * ffill(np.nan_to_num(np.clip(bud / (-np.minimum(q, -0.2) * ew), 0, 1), nan=0.0))
    return out


def ffill(x):
    y, last = np.zeros(len(x)), 0.0
    for i, v in enumerate(x):
        last = v if np.isfinite(v) else last
        y[i] = last
    return y


def premium_path(D, M, P):
    """Exploratory learner of the direction premium: the same conjugate update continued with development data."""
    n, ppy = len(D.days), D.cfg["ppy"]
    kn, k = known_idx(D, 1), 1 / TAU ** 2
    m, sd = np.zeros((n, 2)), np.zeros((n, 2))
    vol = M["vol"] / math.sqrt(ppy)
    x = D.ret_exec / vol
    num = {s: SR0 * k + P[s]["raw"] * P[s]["years"] for s in (0, 1)}
    den = {s: k + P[s]["years"] for s in (0, 1)}
    add = {}
    for j in np.flatnonzero(D.decide & np.isfinite(x)):
        if M["cut"] < kn[j] < n:
            add.setdefault(kn[j], []).append(j)
    for i in range(n):
        for j in add.get(i, []):
            s = int(M["base"][j]); num[s] += x[j] / math.sqrt(ppy); den[s] += 1 / ppy
        for s in (0, 1):
            m[i, s], sd[i, s] = num[s] / den[s], 1 / math.sqrt(den[s])
    return m, sd


if __name__ == "__main__" and sys.argv[1:] == ["priors"]:
    out = {a: premium(a) for a in ("btc", "gold")}
    for a in out:
        D = load(a); M = risk_model(D, False); c = M["cut"]
        i = np.flatnonzero(D.decide & (np.arange(len(D.days)) >= c))[0]
        out[a]["vol_expert_weights"] = dict(zip(HLS, np.round(M["W"][i], 3).tolist()))
        out[a]["shape_sd_skew"] = {s: [round(float(v.std()), 3), round(float(((v / v.std()) ** 3).mean()), 3)] for s, v in ((1, M["shape"][i, 1]), (0, M["shape"][i, 0]))}
        out[a]["rf_missing_dev_days"] = int((D.rf[c:] == 0).sum())
    print(json.dumps(out, indent=1, default=float))
    json.dump(out, open(os.path.join(HERE, "priors.json"), "w"), indent=1, default=float)
