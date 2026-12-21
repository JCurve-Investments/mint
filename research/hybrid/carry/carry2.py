#!/usr/bin/env python3
"""HYB-2 CARRY-2: market-neutral Bitcoin carry challenger vs the BC rules (PREREG_CARRY2.md). Paper only, dev period only.

python3 research/hybrid/carry/carry2.py      -> research/hybrid/carry/out/{results_btc.json, sleeve_btc.csv, forecasts_btc.csv}
Needs research/hybrid/carry/out/hybf_btc.csv (HYB-1 HYBF daily net returns, made by export_hybf.py) for K6/K7.
"""
import os, sys, csv, gzip, json, math, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
STORE = os.path.join(ROOT, "research", "timemachine", "data", "store")
OUT = os.path.join(HERE, "out")
START, END = dt.date(2020, 7, 1), dt.date(2025, 6, 30)  # decisions; holdout (>= 2025-07-01) never read
WARM = dt.date(2020, 1, 1)

TAKER = dict(spot=0.0045, perp=0.0009, dated=0.0013)   # fee + slippage per unit notional traded (BC's Kraken costs)
MAKER = dict(spot=0.0025, perp=0.0002, dated=0.0002)
NOTIONAL = 0.75
EWMA_HL = 7
H_IN, H_OUT = 60, 30
DL_MIN, DL_MAX, DL_ROLL = 21, 200, 7
CASH_HAIRCUT = 0.0025
SEED, NB, BLOCK = 20261221, 2000, 21


def days_between(a, b):
    return [a + dt.timedelta(i) for i in range((b - a).days + 1)]


DAYS = days_between(WARM, END)
IDX = {d: i for i, d in enumerate(DAYS)}
N = len(DAYS)


def load():
    spot, perp, dated = np.full(N, np.nan), np.full(N, np.nan), {}
    with open(os.path.join(HERE, "data", "basis_daily.csv")) as f:
        for r in csv.DictReader(f):
            d = dt.date.fromisoformat(r["day"])
            if d not in IDX:
                continue
            i = IDX[d]
            if r["kind"] == "spot":
                spot[i] = float(r["close"])
            elif r["kind"] == "perp":
                perp[i] = float(r["close"])
            else:
                dated.setdefault(r["symbol"], np.full(N, np.nan))[i] = float(r["close"])
    # funding earned while holding over day D: settlements 08:00 D, 16:00 D, 00:00 D+1
    fund = np.zeros(N)
    cnt = np.zeros(N)
    with gzip.open(os.path.join(STORE, "b_btc_funding_8h_v.csv.gz"), "rt") as f:
        for r in csv.DictReader(f):
            t = dt.datetime.fromisoformat(r["t"].replace("Z", "+00:00"))
            d = t.date() - (dt.timedelta(1) if t.hour == 0 else dt.timedelta(0))
            if d in IDX and t.date() <= END:
                fund[IDX[d]] += float(r["funding_rate_8h"])
                cnt[IDX[d]] += 1
    fund[cnt < 3] = np.nan
    # T-bill rate known at the 00:00 decision of day D (available_at <= D 00:00)
    irx = np.full(N, np.nan)
    rows = []
    with gzip.open(os.path.join(STORE, "y_irx.csv.gz"), "rt") as f:
        for r in csv.DictReader(f):
            rows.append((dt.datetime.fromisoformat(r["available_at"].replace("Z", "+00:00")).date(), float(r["close"])))
    rows.sort()
    j, last = 0, np.nan
    for i, d in enumerate(DAYS):
        while j < len(rows) and rows[j][0] <= d:
            last = rows[j][1]
            j += 1
        irx[i] = last
    expiry = {s: dt.date(2000 + int(s[-6:-4]), int(s[-4:-2]), int(s[-2:])) for s in dated}
    return spot, perp, dated, expiry, fund, irx


def ffill(x):
    x = x.copy()
    for i in range(1, len(x)):
        if np.isnan(x[i]):
            x[i] = x[i - 1]
    return x


def simulate(D, c1=False, c2=False, c3=False, c4=False, cost_mult=1.0):
    """Daily simulation. Decision at day t uses closes of day t-1 and funding settled by 00:00 t; P&L over day t."""
    spot, perp, dated, expiry, fund, irx = D
    S, P = ffill(spot), ffill(perp)
    F = {s: v for s, v in dated.items()}
    costs = {k: v * cost_mult for k, v in (MAKER if c4 else TAKER).items()}
    fz = np.nan_to_num(fund)
    lam = 0.5 ** (1 / EWMA_HL)
    E = 10000.0
    leg, q = None, 0.0           # leg: None, "perp" or a dated symbol
    pending = None               # (target_on, target_leg) for maker fills one day late
    rows = []
    ew = np.nan
    for t in range(1, N):
        d = DAYS[t]
        known_f = fz[t - 1]
        ew = known_f if ew != ew else lam * ew + (1 - lam) * known_f
        if d < START:
            continue
        s0 = S[t - 1]
        f7 = np.nanmean(fund[max(0, t - 7):t]) * 365
        fhat = ew * 365
        # nearest quarterly with DL_MIN..DL_MAX days left (known closes only)
        best, b, dl = None, np.nan, None
        for s, ex in sorted(expiry.items(), key=lambda kv: kv[1]):
            left = (ex - d).days
            if DL_MIN <= left <= DL_MAX and not np.isnan(F[s][t - 1]):
                best, dl = s, left
                b = (F[s][t - 1] / s0 - 1) * 365 / left
                break
        cur_b, cur_dl = np.nan, None
        if leg not in (None, "perp"):
            cur_dl = (expiry[leg] - d).days
            if not np.isnan(F[leg][t - 1]) and cur_dl > 0:
                cur_b = (F[leg][t - 1] / s0 - 1) * 365 / cur_dl
        # --- decide target state
        in_trade = leg is not None if pending is None else pending[1] is not None
        state_leg = leg if pending is None else pending[1]
        y = fhat
        if c2:
            y = max(fhat, b if not np.isnan(b) else -1e9, cur_b if not np.isnan(cur_b) else -1e9)
        sh = costs["perp"]
        rt = 2 * (costs["spot"] + sh)
        if c1 or c2:
            go = (y * H_IN / 365 > rt) if not in_trade else not (y * H_OUT / 365 < -rt / 2)
        else:
            go = (f7 > 0.05) if not in_trade else (f7 > 0)
        tgt = None
        if go:
            tgt = state_leg if in_trade else "perp"
            if c2:
                sw = costs["perp"] + costs["dated"]
                if tgt == "perp" and best and (b - fhat) * dl / 365 > (sw if in_trade else costs["dated"] - costs["perp"]):
                    tgt = best
                elif tgt not in (None, "perp"):
                    left = (expiry[tgt] - d).days
                    if left <= DL_ROLL or np.isnan(cur_b):
                        tgt = best if (best and (b - fhat) * dl / 365 > sw) else "perp"
                    elif (fhat - cur_b) * left / 365 > sw:
                        tgt = "perp"
            if tgt not in (None, "perp") and (expiry[tgt] - d).days <= 1:
                tgt = "perp"
        # --- execute (taker now, maker one day later)
        exec_tgt = tgt
        if c4:  # an order placed at t-1 fills now; a new order placed now fills at t+1
            exec_tgt = pending[1] if pending is not None else leg
            pending = (t + 1, tgt) if tgt != exec_tgt else None
        cost = 0.0
        trade_day = False
        if exec_tgt != leg:
            trade_day = True
            if leg is None:          # enter
                q = NOTIONAL * E / s0
                cost += q * s0 * (costs["spot"] + costs["perp" if exec_tgt == "perp" else "dated"])
            elif exec_tgt is None:   # exit both legs
                cost += q * s0 * (costs["spot"] + costs["perp" if leg == "perp" else "dated"])
                q = 0.0
            else:                    # switch / roll the short leg
                cost += q * s0 * (costs["perp" if leg == "perp" else "dated"] + costs["perp" if exec_tgt == "perp" else "dated"])
            leg = exec_tgt
        elif leg is not None and abs(q * s0 / (NOTIONAL * E) - 1) > 0.10:   # BC's daily resize band
            nq = NOTIONAL * E / s0
            cost += abs(nq - q) * s0 * (costs["spot"] + costs["perp" if leg == "perp" else "dated"])
            q = nq
        # --- P&L over day t
        pnl_basis = pnl_fund = cash = 0.0
        if leg == "perp":
            pnl_basis = q * ((S[t] - s0) - (P[t] - P[t - 1]))
            pnl_fund = q * P[t - 1] * fz[t]
        elif leg is not None:
            ft = F[leg][t] if not np.isnan(F[leg][t]) else F[leg][t - 1]
            pnl_basis = q * ((S[t] - s0) - (ft - F[leg][t - 1]))
        if c3 and leg is None and not trade_day and not np.isnan(irx[t]):
            cash = E * max(0.0, irx[t] / 100 - CASH_HAIRCUT) / 365
        E1 = E + pnl_basis + pnl_fund + cash - cost
        rows.append(dict(date=d.isoformat(), ret=E1 / E - 1, equity=E1, leg=leg or "", in_trade=int(leg is not None),
                         fund=pnl_fund / E, basis=pnl_basis / E, cash=cash / E, cost=cost / E, f7=f7, fhat=fhat,
                         b=b, best=best or "", dl=dl if dl else ""))
        E = E1
    return rows


def metrics(r):
    x = np.array([v["ret"] for v in r])
    eq = np.cumprod(1 + x)
    yrs = len(x) / 365
    sd = x.std() * math.sqrt(365)
    gross_abs = sum(abs(v["fund"]) + abs(v["basis"]) + v["cash"] for v in r)
    held = np.array([v["in_trade"] for v in r])
    years = {}
    for v in r:
        years.setdefault(v["date"][:4], []).append(v["ret"])
    return dict(cagr_pct=round((eq[-1] ** (1 / yrs) - 1) * 100, 2), sharpe=round(x.mean() * 365 / sd, 2) if sd else None,
                maxdd_pct=round(float((eq / np.maximum.accumulate(eq) - 1).min()) * 100, 2),
                time_in_trade=round(float(held.mean()), 3), round_trips=int((np.diff(np.r_[0, held]) == 1).sum()),
                funding_pct=round(sum(v["fund"] for v in r) * 100, 2), basis_pct=round(sum(v["basis"] for v in r) * 100, 2),
                cash_pct=round(sum(v["cash"] for v in r) * 100, 2), cost_pct=round(sum(v["cost"] for v in r) * 100, 2),
                cost_share_of_gross_pct=round(100 * sum(v["cost"] for v in r) / max(gross_abs, 1e-12), 1),
                dated_share_of_trade_days=round(float(np.mean([v["leg"] not in ("", "perp") for v in r if v["in_trade"]])) if held.any() else 0, 3),
                per_year_pct={y: round((np.prod(1 + np.array(v)) - 1) * 100, 2) for y, v in years.items()})


def stat_boot(x, seed=SEED, nb=NB, block=BLOCK):
    """Stationary bootstrap of the annualised mean daily difference: 90% CI and one-sided p (H0: mean <= 0)."""
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    p = 1 / block
    means = np.empty(nb)
    for k in range(nb):
        idx = np.empty(n, int)
        idx[0] = rng.integers(n)
        new = rng.random(n) < p
        starts = rng.integers(0, n, n)
        for i in range(1, n):
            idx[i] = starts[i] if new[i] else (idx[i - 1] + 1) % n
        means[k] = x[idx].mean()
    m = x.mean() * 365
    centred = (means - x.mean()) * 365
    pval = float((centred >= m).mean())
    return dict(mean_ann_pct=round(m * 100, 3), ci90_pct=[round(float(np.quantile(means * 365, 0.05)) * 100, 3),
                                                          round(float(np.quantile(means * 365, 0.95)) * 100, 3)],
                p_one_sided=round(max(pval, 1 / nb), 4))


def sharpe(x):
    x = np.asarray(x)
    return float(x.mean() / x.std() * math.sqrt(365)) if x.std() else 0.0


def maxdd(x):
    eq = np.cumprod(1 + np.asarray(x))
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def holm(ps):
    order = sorted(ps, key=lambda k: ps[k])
    out, run = {}, 0.0
    for j, k in enumerate(order):
        run = max(run, min(1.0, ps[k] * (len(ps) - j)))
        out[k] = round(run, 4)
    return out


def load_hybrid():
    path = os.path.join(OUT, "hybf_btc.csv")
    h = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            h[r["date"]] = (float(r["held"]), float(r["net"]))
    return h


def combine_invvol(dates, rh, rc):
    """PREREG_HYB2 rule: inverse-volatility weights on trailing 365 days, refitted at each quarter start."""
    w = np.full(len(dates), np.nan)
    cur = None
    for i, d in enumerate(dates):
        if cur is None or (d[5:] in ("01-01", "04-01", "07-01", "10-01")):
            lo = max(0, i - 365)
            if i - lo >= 60:
                sh, sc = np.std(rh[lo:i]), np.std(rc[lo:i])
                cur = (1 / sh) / (1 / sh + 1 / sc) if sh > 0 and sc > 0 else 1.0
            else:
                cur = 1.0 if cur is None else cur  # first quarter: hybrid alone until 60 days of sleeve history
        w[i] = cur
    return w * rh + (1 - w) * rc, w


def combine_idle(rows_c, held_h, rh, costs=TAKER):
    """K7: CX runs on the share of equity the hybrid leaves idle (1-|w|). Share updated only when >0.10 off (BC band);
    resize costs on the change of carry notional while in the trade."""
    share, out, shares = None, [], []
    for i, v in enumerate(rows_c):
        idle = max(0.0, 1 - abs(held_h[i]))
        cost = 0.0
        if share is None or abs(idle - share) > 0.10:
            if share is not None and v["in_trade"]:
                leg_c = costs["perp"] if v["leg"] == "perp" else costs["dated"]
                cost = abs(idle - share) * NOTIONAL * (costs["spot"] + leg_c)
            share = idle
        out.append(rh[i] + share * v["ret"] - cost)
        shares.append(share)
    return np.array(out), np.array(shares)


def main():
    os.makedirs(OUT, exist_ok=True)
    D = load()
    runs = {
        "B0": simulate(D),
        "B0+C1": simulate(D, c1=True),
        "B0+C1+C2": simulate(D, c1=True, c2=True),
        "B0+C3": simulate(D, c3=True),
        "B0+C4": simulate(D, c4=True),
        "CX": simulate(D, c1=True, c2=True, c3=True, c4=True),
        "B0_cost2x": simulate(D, cost_mult=2),
        "X_C1C3C4": simulate(D, c1=True, c3=True, c4=True),   # exploratory (amendment 1): CX without the failed C2
        "CX_cost2x": simulate(D, c1=True, c2=True, c3=True, c4=True, cost_mult=2),
    }
    res = dict(window=[START.isoformat(), END.isoformat()], metrics={k: metrics(v) for k, v in runs.items()}, tests={})
    R = {k: np.array([x["ret"] for x in v]) for k, v in runs.items()}
    dates = [x["date"] for x in runs["B0"]]
    pairs = dict(K1=("B0+C1", "B0"), K2=("B0+C1+C2", "B0+C1"), K3=("B0+C3", "B0"), K4=("B0+C4", "B0"), K5=("CX", "B0"))
    for k, (a, b) in pairs.items():
        res["tests"][k] = dict(test=f"{a} vs {b}", **stat_boot(R[a] - R[b]), sharpe_a=round(sharpe(R[a]), 2),
                               sharpe_b=round(sharpe(R[b]), 2), maxdd_a_pct=round(maxdd(R[a]) * 100, 2), maxdd_b_pct=round(maxdd(R[b]) * 100, 2))
    res["tests"]["K5"]["extra_pass"] = bool(res["tests"]["K5"]["sharpe_a"] > res["tests"]["K5"]["sharpe_b"]
                                            and res["tests"]["K5"]["maxdd_a_pct"] >= res["tests"]["K5"]["maxdd_b_pct"])
    # hybrid
    hp = os.path.join(OUT, "hybf_btc.csv")
    if os.path.exists(hp):
        H = load_hybrid()
        rh = np.array([H[d][1] for d in dates])
        held = np.array([H[d][0] for d in dates])
        comb6, w6 = combine_invvol(dates, rh, R["CX"])
        comb7, sh7 = combine_idle(runs["CX"], held, rh, MAKER)
        for k, comb, extra in (("K6", comb6, dict(hybrid_weight_mean=round(float(np.mean(w6)), 3))),
                               ("K7", comb7, dict(carry_share_mean=round(float(np.mean(sh7)), 3)))):
            res["tests"][k] = dict(test=f"hybrid+CX ({'inverse-vol split' if k == 'K6' else 'idle capital'}) vs hybrid",
                                   **stat_boot(comb - rh), sharpe_a=round(sharpe(comb), 3), sharpe_b=round(sharpe(rh), 3),
                                   maxdd_a_pct=round(maxdd(comb) * 100, 2), maxdd_b_pct=round(maxdd(rh) * 100, 2),
                                   cagr_a_pct=round((np.prod(1 + comb) ** (365 / len(comb)) - 1) * 100, 2),
                                   cagr_b_pct=round((np.prod(1 + rh) ** (365 / len(rh)) - 1) * 100, 2), **extra)
        # also report B0 (BC rules) on idle capital, to separate the CX upgrade from simply adding carry
        c7b, _ = combine_idle(runs["B0"], held, rh, TAKER)
        res["reported_K7_with_B0"] = dict(**stat_boot(c7b - rh), sharpe=round(sharpe(c7b), 3),
                                          cagr_pct=round((np.prod(1 + c7b) ** (365 / len(c7b)) - 1) * 100, 2))
        res["reported_K7_CX_vs_B0_overlay"] = stat_boot(comb7 - c7b)
        # Amendment 1 (exploratory, written after K1-K7 results, outside the Holm family): ONE book. Spot inventory of 75%
        # of equity, perp short of (75% - w_hybrid): the hybrid's long view only shrinks the hedge, so hybrid trades stay on
        # the perp (already costed in the hybrid) and the carry sleeve keeps its full notional. Return = hybrid + sleeve.
        expl = {}
        for name in ("CX", "X_C1C3C4", "B0"):
            k8 = rh + R[name]
            expl[name] = dict(**stat_boot(k8 - rh), sharpe=round(sharpe(k8), 3), maxdd_pct=round(maxdd(k8) * 100, 2),
                              cagr_pct=round((np.prod(1 + k8) ** (365 / len(k8)) - 1) * 100, 2),
                              hybrid_max_w=round(float(np.max(np.abs(held))), 3),
                              share_days_w_above_075=round(float(np.mean(np.abs(held) > NOTIONAL)), 3))
        res["exploratory_K8_one_book"] = expl
        with open(os.path.join(OUT, "combined_btc.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "hybrid_net", "cx_net", "k6_combined", "k6_hybrid_weight", "k7_combined", "k7_carry_share"])
            for i, d in enumerate(dates):
                w.writerow([d, f"{rh[i]:.6g}", f"{R['CX'][i]:.6g}", f"{comb6[i]:.6g}", f"{w6[i]:.4f}", f"{comb7[i]:.6g}", f"{sh7[i]:.4f}"])
    ps = {k: v["p_one_sided"] for k, v in res["tests"].items()}
    adj = holm(ps)
    for k, v in res["tests"].items():
        v["p_holm"] = adj[k]
        v["passed"] = bool(v["ci90_pct"][0] > 0 and adj[k] < 0.05 and
                           (k not in ("K5", "K6", "K7") or (v["sharpe_a"] > v["sharpe_b"] and (k != "K5" or v["extra_pass"]))))
    # top-episode share for CX
    cx = runs["CX"]
    eps, cur = [], 0.0
    for v in cx:
        if v["in_trade"]:
            cur += v["ret"]
        elif cur:
            eps.append(cur)
            cur = 0.0
    if cur:
        eps.append(cur)
    eps.sort(reverse=True)
    res["CX_episodes"] = dict(n=len(eps), top5_share_pct=round(100 * sum(eps[:5]) / sum(eps), 1) if sum(eps) else None)
    with open(os.path.join(OUT, "results_btc.json"), "w") as f:
        json.dump(res, f, indent=1)
    with open(os.path.join(OUT, "sleeve_btc.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "b0_net", "cx_net", "cx_leg", "cx_in_trade", "fhat_ann", "basis_ann", "f7_ann"])
        for a, c in zip(runs["B0"], cx):
            w.writerow([a["date"], f"{a['ret']:.6g}", f"{c['ret']:.6g}", c["leg"], c["in_trade"], f"{c['fhat']:.5f}",
                        "" if np.isnan(c["b"]) else f"{c['b']:.5f}", f"{c['f7']:.5f}"])
    # INTERFACE-style feature file (values known at 00:00 UTC; no outcomes); rules have no fitted parameters, so frozen = same
    with open(os.path.join(OUT, "forecasts_btc.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "model", "carry_fhat_ann", "carry_basis_ann", "carry_in_trade", "insample"])
        for c in cx:
            for m in ("carry2", "carry2_frozen"):
                w.writerow([c["date"], m, f"{c['fhat']:.5f}", "" if np.isnan(c["b"]) else f"{c['b']:.5f}", c["in_trade"], 0])
    print(json.dumps(dict(metrics={k: {kk: vv for kk, vv in v.items() if kk != "per_year_pct"} for k, v in res["metrics"].items()},
                          tests=res["tests"]), indent=1))


if __name__ == "__main__":
    main()
