#!/usr/bin/env python3
"""MI-1 Track E, step 2 (post-registration diagnostics, all exploratory): look-ahead check, decision journal, skill/luck
attribution, champion-challenger e-process, power of profit against proper scores. Writes learning.json, journal_example.csv.gz"""
import gzip, csv
from evaluate import *


def causality(asset, trials=6):
    """Scramble every value that becomes known after day k; decisions up to k must not change."""
    base = load(asset); P = premium(asset, base)
    out = {}
    ref = {"D_L": decide(base, risk_model(base, True), P, asset)[0], "D_F": decide(base, risk_model(base, False), P, asset)[0]}
    ref.update({k: v for k, v in alternatives(base, risk_model(base, False), P, asset).items()})
    i0, i1 = phase2.window(base); rng = np.random.default_rng(1); bad = {k: 0 for k in ref}
    for k in rng.integers(i0 + 50, i1 - 50, trials):
        D = load(asset); n = len(D.days); fut = np.arange(n) > k; kn = known_idx(D, 1)
        D.px = np.where(fut, D.px * np.exp(np.cumsum(rng.normal(0, .05, n) * fut)), D.px)
        D.ret_known = np.where(fut & np.isfinite(D.ret_known), rng.normal(0, .06, n), D.ret_known)
        D.ret_exec = np.where((kn > k) & np.isfinite(D.ret_exec), rng.normal(0, .06, n), D.ret_exec)
        D.funding_daily = np.where(np.arange(n) >= k, rng.normal(0, .002, n), D.funding_daily); D.rf = np.where(fut, .5, D.rf)
        ML, MF = risk_model(D, True), risk_model(D, False)
        new = {"D_L": decide(D, ML, P, asset)[0], "D_F": decide(D, MF, P, asset)[0], **alternatives(D, MF, P, asset)}
        for q in ref: bad[q] += int(np.abs(new[q][:k + 1] - ref[q][:k + 1]).max() > 1e-9)
    return dict(trials=trials, violations=bad)


def eprocess(d, lag=H):
    """Anytime-valid evidence that mean(d) > 0 (d >0 favours the challenger). Overlapping outcomes: average of `lag`
    e-processes on interleaved non-overlapping subsequences. d is scaled by a predictable bound and clipped to [-1, 1]."""
    n = len(d); E = np.ones((lag, n))
    for o in range(lag):
        e, hist = 1.0, []
        for i in range(n):
            if i % lag == o:
                if len(hist) >= 20:
                    h = np.array(hist); sc = 5 * h.std() + 1e-12
                    y = np.clip(h / sc, -1, 1); lam = np.clip(y.mean() / (y.var() + y.mean() ** 2 + 1e-9), 0, 0.5)
                    e *= 1 + lam * float(np.clip(d[i] / sc, -1, 1))
                hist.append(d[i])
            E[o, i] = e
    return E.mean(0)


def journal(asset, D, M, P, w, log, wC, r, rC, i0, i1):
    ppy, a = D.cfg["ppy"], D.cfg; v1 = M["vol"] / math.sqrt(ppy)
    base = M["base"]; kn = known_idx(D, 1); rows = []
    ew = u3.ewma_vol(D) * math.sqrt(H / ppy); idx = [i for i in np.flatnonzero(D.decide) if i0 <= i < i1]
    num, den, pend = np.zeros(2), np.full(2, 1 / TAU ** 2), []
    cr, pt = crps_series(D, M, P, [i for i in idx if np.isfinite(M["fwd"][i])])
    nxt = dict(zip(idx[:-1], idx[1:])); nxt[idx[-1]] = i1
    for i in idx:
        for j in [j for j in pend if kn[j] <= i]:          # error estimate uses known outcomes only
            s = base[j]; num[s] += (D.ret_exec[j] / v1[j] - P[s]["post"] / math.sqrt(ppy)) / math.sqrt(ppy); den[s] += 1 / ppy
            pend.remove(j)
        s = base[i]; pend.append(i); sl = slice(i, nxt[i])
        def exp_g(h, cost):
            days = nxt[i] - i
            return h * (P[s]["post"] / math.sqrt(ppy) * v1[i]) - h * D.funding_daily[max(0, i - 7):i].mean() * days - .5 * h * h * v1[i] ** 2 - cost
        g, gC = np.log1p(r["net"][sl]).sum(), np.log1p(rC["net"][sl]).sum()
        eg, egC = exp_g(r["held"][i], r["cost"][sl].sum()), exp_g(rC["held"][i], rC["cost"][sl].sum())
        sysb = r["held"][i] * v1[i] * (num[s] / den[s]) / math.sqrt(ppy)
        p, x = r["held"][i - 1], r["held"][i]
        act = ("cash" if x < 1e-9 else "enter") if p < 1e-9 else "exit" if x < 1e-9 else "maintain" if abs(x - p) < 1e-9 else "increase" if x > p else "reduce"
        L = log[i]
        rows.append(dict(date=str(D.days[i]), trend=int(s), action=act, w=round(float(x), 2), w_C=round(float(rC["held"][i]), 3), vol=round(float(M["vol"][i]), 4),
            premium_sr=round(P[s]["post"], 3), p_up=round(L["p_up"], 3), hurdle_5s=round(L["hurdle"], 5), es5=round(L["es"], 4), cap=round(L["cap"], 3),
            **{"U_" + q: (round(L["scores"][q], 6) if q in L["scores"] else "") for q in ("enter", "increase", "maintain", "reduce", "exit", "cash")},
            exp_growth=round(float(eg), 6), realised_growth=round(float(g), 6), est_error=round(float(sysb), 6), luck=round(float(g - eg - sysb), 6),
            luck_sd=round(float(x * v1[i]), 6), exp_edge_vs_C=round(float(eg - egC), 6), real_edge_vs_C=round(float(g - gC), 6),
            edge_sd=round(float(abs(x - rC["held"][i]) * v1[i]), 6), crps=round(float(cr[i]), 4) if np.isfinite(cr[i]) else "", pit=round(float(pt[i]), 3) if np.isfinite(pt[i]) else ""))
    return rows


def attribution(rows):
    A = lambda k, m=None: np.array([float(r[k]) for r in rows if m is None or m(r)])
    out = {}
    for y in ["2020", "2021", "2022", "2023", "2024", "2025", "20"]:
        m = lambda r: r["date"].startswith(y)
        e, g, b, l, sd = (A(k, m) for k in ("exp_growth", "realised_growth", "est_error", "luck", "luck_sd"))
        ee, er, es = (A(k, m) for k in ("exp_edge_vs_C", "real_edge_vs_C", "edge_sd"))
        out["all" if y == "20" else y] = dict(realised_pct=round(100 * g.sum(), 1), expected_at_decision_pct=round(100 * e.sum(), 1),
            known_forecast_error_pct=round(100 * b.sum(), 1), luck_pct=round(100 * l.sum(), 1), luck_z=round(float((g - e).sum() / math.sqrt((sd ** 2).sum())), 2) if sd.any() else None,
            edge_vs_C_expected_pct=round(100 * ee.sum(), 1), edge_vs_C_realised_pct=round(100 * er.sum(), 1), edge_z=round(float((er - ee).sum() / math.sqrt((es ** 2).sum())), 2))
    q = {}                                                  # decision quality x outcome, days where D and C differ
    for r in rows:
        if r["edge_sd"] > 0:
            k = ("good" if r["exp_edge_vs_C"] > 0 else "bad") + "_decision_" + ("good" if r["real_edge_vs_C"] > 0 else "bad") + "_outcome"
            q[k] = q.get(k, 0) + 1
    out["quadrants_days"] = q
    sc = {}
    for nm, f in (("held", lambda r: r["w"] > 0), ("rejected_cash", lambda r: r["w"] == 0), ("trend_on", lambda r: r["trend"] == 1), ("trend_off", lambda r: r["trend"] == 0)):
        c = np.array([r["crps"] for r in rows if f(r) and r["crps"] != ""], float); p = np.array([r["pit"] for r in rows if f(r) and r["pit"] != ""], float)
        if len(c) > 20: sc[nm] = dict(n=len(c), crps=round(c.mean(), 4), mean_pit=round(p.mean(), 3), below_5pct=round(float((p <= .05).mean()), 3), above_95pct=round(float((p > .95).mean()), 3))
    out["scores_by_group"] = sc
    return out


def power(asset, D, M, te):
    """Years/sessions to 80% power, one-sided 5%. Residuals: the asset's own standardised 1-session outcomes."""
    ppy = D.cfg["ppy"]; i0, i1 = phase2.window(D)
    z = (D.ret_exec / (M["vol"] / math.sqrt(ppy)))[i0:i1][D.decide[i0:i1]]; z = z[np.isfinite(z)]; z = (z - z.mean()) / z.std()
    ku = float((z ** 4).mean()); K = 2.486 ** 2
    out = dict(kurtosis=round(ku, 1), profit_years={n: {f"{e}pct": round(K * (t / e) ** 2, 1) for e in (2, 5, 10)} for n, t in te.items()})
    v = {}; z2 = z ** 2; nb = 20
    for e in (0.1, 0.2, 0.3, 0.5):                          # frozen volatility too low by e; challenger has it right
        k2 = (1 / (1 + e)) ** 2
        d = 0.5 * (np.log(k2) + z2 / k2 - z2)                # Gaussian log-score gain per session
        bl = d[:len(d) // nb * nb].reshape(-1, nb).mean(1); sd = bl.std() * math.sqrt(nb)
        b2 = (z2[:len(z2) // nb * nb].reshape(-1, nb).mean(1)).std() * math.sqrt(nb)   # direct test: mean(z^2) != 1
        v[f"{int(e * 100)}pct"] = dict(sessions_score_difference=round(K * (sd / d.mean()) ** 2),
            sessions_direct_bias_test=round(K * (b2 / k2 / (1 / k2 - 1)) ** 2), years_profit_sharpe_0_65=round(K * 4 / (0.65 * e) ** 2), growth_value_pct_yr={f"sharpe_{s}": round(100 * .5 * s * s * e * e, 2) for s in (0.65, 1.3)})
    out["volatility_error"] = v
    s = {}                                                   # a true directional improvement of delta Sharpe: score test = profit test
    rng = np.random.default_rng(3); T = int(10 * ppy)
    for dl in (0.3, 0.6, 1.0):
        sg = np.sign(rng.normal(size=(1500, T))); m = dl / math.sqrt(ppy)
        x = z[rng.integers(0, len(z), (1500, T))] + sg * m
        score = 0.5 * (x ** 2 - (x - sg * m) ** 2); pnl = sg * x
        t = lambda q: q.mean(1) / q.std(1) * math.sqrt(T) > 1.645
        s[f"sharpe_gain_{dl}"] = dict(years_80=round(K / dl ** 2, 1), power_10y_profit=round(float(t(pnl).mean()), 2), power_10y_logscore=round(float(t(score).mean()), 2))
    out["direction"] = s
    return out


def eprocess_sim(M, D, e, alpha=0.05, reps=200, T=750, seed=5):
    ppy = D.cfg["ppy"]; i0, i1 = phase2.window(D)
    z = (D.ret_exec / (M["vol"] / math.sqrt(ppy)))[i0:i1][D.decide[i0:i1]]; z = z[np.isfinite(z)]; z = z / z.std()
    rng = np.random.default_rng(seed); st = []
    for _ in range(reps):
        x = np.concatenate([z[s:s + 20] for s in rng.integers(0, len(z) - 20, T // 20 + 1)])[:T]; k2 = (1 + e) ** -2
        d = 0.5 * (np.log(k2) + x ** 2 / k2 - x ** 2) if e else 0.5 * (x[::-1] ** 2 - x ** 2)
        E = eprocess(d, 1); h = np.flatnonzero(E >= 1 / alpha); st.append(h[0] if len(h) else T + 1)
    st = np.array(st); return dict(promoted_within_T_pct=round(100 * float((st <= T).mean()), 1), median_sessions=int(np.median(st)) if (st <= T).mean() > .5 else None, T=T)


def sharpe_diff(x, y, reps=2000, b=20):
    sh = lambda q: q.mean(-1) / q.std(-1) * math.sqrt(365)
    rng = np.random.default_rng(31); n = len(x)
    ix = (rng.integers(0, n - b, (reps, n // b))[:, :, None] + np.arange(b)).reshape(reps, -1)
    v = sh(x[ix]) - sh(y[ix])
    return dict(diff=round(float(sh(x) - sh(y)), 2), ci90=[round(float(np.quantile(v, q)), 2) for q in (.05, .95)], p_one_sided=float((v <= 0).mean()))


def main():
    out = {}
    fh = gzip.open(os.path.join(HERE, "journal_example.csv.gz"), "wt", newline=""); wr = None
    for a in ("btc", "gold"):
        D = load(a); P = premium(a); i0, i1 = phase2.window(D); ppy = D.cfg["ppy"]
        ML, MF = risk_model(D, True), risk_model(D, False)
        wL, lg = decide(D, ML, P, a); wF, lgF = decide(D, MF, P, a); W = alternatives(D, MF, P, a)
        r, rF, rC, rQ, bh = sim.run(D, wL), sim.run(D, wF), sim.run(D, W["C"], band=.1), sim.run(D, W["CONFORMAL"], band=.1), sim.run(D, np.ones(len(wL)))
        o = dict(causality=causality(a))
        rows = journal(a, D, ML, P, wL, lg, W["C"], r, rC, i0, i1)
        for x in rows:
            x = dict(asset=a, **x)
            if wr is None: wr = csv.DictWriter(fh, list(x)); wr.writeheader()
            wr.writerow(x)
        o["attribution"] = attribution(rows)
        days = [i for i in np.flatnonzero(D.decide) if i0 <= i < i1 and np.isfinite(ML["fwd"][i])]
        dd = (crps_series(D, MF, P, days)[0] - crps_series(D, ML, P, days)[0])[days]; E = eprocess(dd)
        o["champion_challenger_L_vs_F"] = dict(max_e=round(float(E.max()), 2), final_e=round(float(E[-1]), 3), needed=20, promoted=bool(E.max() >= 20))
        q = lambda v: u3.qlike_series(D, v, u3.dev_mask(D))[0]
        qe, ql, qf = q(u3.ewma_vol(D)), q(ML["vol"]), q(MF["vol"])
        o["qlike_1session"] = dict(ewma20=float(qe.mean()), learning=float(ql.mean()), frozen=float(qf.mean()), learning_vs_ewma20=u3.paired_boot(qe - ql, 9), frozen_vs_ewma20=u3.paired_boot(qe - qf, 10), learning_vs_frozen=u3.paired_boot(qf - ql, 11))
        # realised 5-session dispersion against the forecast, and drift error by trend state
        s = ML["base"][days]; zz = ML["z"][days]
        o["systematic_error"] = {("trend_on" if k else "trend_off"): dict(n=int((s == k).sum()), forecast_sharpe=round(P[k]["post"], 2), realised_sharpe=round(float(zz[s == k].mean() * math.sqrt(ppy / H)), 2), se=round(math.sqrt(ppy / (s == k).sum()), 2)) for k in (1, 0)}
        # fragility on common windows: remove the days of C's five best trades, or each book's best five months
        lg_ = {k: np.log1p(x["net"][i0:i1]) for k, x in (("D_L", r), ("D_F", rF), ("C", rC), ("BH", bh), ("CONFORMAL", rQ))}
        h = rC["held"][i0:i1]; ep, cur = [], None
        for j in range(len(h) + 1):
            on = j < len(h) and h[j] > 1e-9
            if on and cur is None: cur = j
            if not on and cur is not None: ep.append((lg_["C"][cur:j].sum(), cur, j)); cur = None
        keep = np.ones(len(h), bool)
        for _, s0, s1 in sorted(ep, reverse=True)[:5]: keep[s0:s1] = False
        yrs = len(h) / 365; mon = np.array([d.year * 12 + d.month for d in D.days[i0:i1]])
        fr = {}
        for k, x in lg_.items():
            ms = np.sort([x[mon == m].sum() for m in np.unique(mon)])[::-1]
            fr[k] = dict(cagr=round(100 * (math.exp(x.sum() / yrs) - 1), 1), without_C_best5_windows=round(100 * (math.exp(x[keep].sum() / yrs) - 1), 1), without_own_best5_months=round(100 * (math.exp((x.sum() - ms[:5].sum()) / yrs) - 1), 1))
        o["fragility"] = fr
        # is the conformal gain just a larger C?  regress on C instead of buy-and-hold
        o["conformal_alpha_on_C"] = u3.boot_alpha((rQ["net"] - rC["net"])[i0:i1], rC["net"][i0:i1], 21)
        o["spanning_D_L_on_C"] = u3.boot_alpha(r["net"][i0:i1], rC["net"][i0:i1], 23)
        o["sharpe_diff_D_L_minus_C"] = sharpe_diff(r["net"][i0:i1], rC["net"][i0:i1])
        o["learning_gain_alpha_on_frozen"] = u3.boot_alpha((r["net"] - rF["net"])[i0:i1], rF["net"][i0:i1], 22)
        R = json.load(open(os.path.join(HERE, "results.json")))["results"][a]["cost_x1"]
        o["power"] = power(a, D, ML, {"D_vs_C": R["D_L_vs_C"]["tracking_error_pct"], "learning_vs_frozen": R["D_L_vs_D_F"]["tracking_error_pct"]})
        o["eprocess_sim"] = {k: eprocess_sim(ML, D, e) for k, e in (("no_difference", 0), ("vol_error_20pct", .2), ("vol_error_50pct", .5))}
        out[a] = o
    fh.close()
    json.dump(out, open(os.path.join(HERE, "learning.json"), "w"), indent=1, default=float)
    print(json.dumps(out, indent=None, default=float).replace('"', ''))


if __name__ == "__main__":
    main()
