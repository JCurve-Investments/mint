"""Primary tests A1-A4 + registered sensitivities + changed days. Rules: PREREG.md. Writes out/ev_rule.json, out/changed_days_*.csv"""
import csv, json, os, math
import numpy as np
from lib import HERE, Setup, sim, phase2, u3
R = lambda x, k=4: round(float(x), k)

def stat(d, bh, seed):
    a = phase2.alpha_boot(d, bh, seed); a["p_one_sided"] = float(a["p_one_sided"])
    se = (a["ci90"][1] - a["ci90"][0]) / 3.29; a["mde_alpha_pct"] = R(2.49 * se, 2)
    pb = u3.paired_boot(d, seed); a["mean_diff_pct_yr"] = R(pb["mean"] * 36500, 2)
    a["mean_diff_ci90"] = [R(v * 36500, 2) for v in pb["ci90"]]; a["mean_diff_p"] = pb["p_one_sided"]
    return a

def asset_run(asset, stress=1.0, detail=True):
    s = Setup(asset, stress); D, sl = s.D, slice(s.i0, s.i1)
    W, L = s.payoffs(); ev = s.p * W - (1 - s.p) * L - s.c
    w = dict(C=s.base * s.size, U3ML=s.w_ml, U3EV=s.weights(ev > 0))
    if detail:
        fund21 = D.funding_daily * 21
        for nm, kw in (("S1_volscaled", dict(scaled=True)), ("S2_roll3y", dict(window_days=1095)), ("S4_median", dict(est=np.median))):
            a, b = s.payoffs(**kw); w[nm] = s.weights(s.p * a - (1 - s.p) * b - s.c > 0)
        w["S3_funding"] = s.weights(ev - fund21 > 0)
        w["S6_shortcut"] = s.weights((2 * s.p - 1) * (s.p * W + (1 - s.p) * L) - s.c > 0)
        g = np.full(len(D.days), np.nan); cache = {}
        for i, tr in s.refit_map().items():
            if id(tr) not in cache:
                mu, sd = s.X[tr].mean(0), s.X[tr].std(0); sd[sd == 0] = 1
                Z = np.c_[np.ones(len(tr)), (s.X[tr] - mu) / sd]; P = np.eye(Z.shape[1]); P[0, 0] = 0
                cache[id(tr)] = (mu, sd, np.linalg.solve(Z.T @ Z + P, Z.T @ s.f[tr]))
            mu, sd, b = cache[id(tr)]
            g[i] = b[0] + ((s.X[i] - mu) / sd) @ b[1:]
        w["S5_ridge"] = s.weights(g > s.c)
        z = Setup(asset, stress, frozen=True); a, b = z.payoffs()
        w["U3ML_frozen"] = z.w_ml; w["S7_frozen"] = z.weights(z.p * a - (1 - z.p) * b - z.c > 0)
    res = {k: s.run(v) for k, v in w.items()}
    res["BH"] = sim.run(D, np.ones(len(D.days)))
    for k in ("C", "U3ML", "U3EV"):
        e = float(np.abs(res[k]["held"][sl]).mean()); res["X_" + k] = sim.run(D, np.ones(len(D.days)) * e)
    met = {k: sim.metrics(D, r | dict(label=k)) for k, r in res.items()}
    bh = res["BH"]["net"][sl]; T = {}
    sd0 = 20261230 + (0 if asset == "btc" else 2); d = lambda a, b: (res[a]["net"] - res[b]["net"])[sl]
    for n, b in ((1, "U3ML"), (2, "C")):
        same = np.allclose(res["U3EV"]["held"], res[b]["held"])
        T[f"A{n + (0 if asset == 'btc' else 2)} {asset} U3EV-{b}"] = dict(p_one_sided=1.0, identical=True, alpha_pct=0.0) if same else stat(d("U3EV", b), bh, sd0 + n)
    out = dict(tests=T, metrics=met)
    if not detail: return out
    out["sensitivity"] = {k: dict(vs_U3ML=stat(d(k, "U3ML"), bh, sd0 + 50), vs_C=stat(d(k, "C"), bh, sd0 + 60)) for k in w if k.startswith("S")}
    on = np.zeros(len(D.days), bool); on[sl] = True; on &= D.decide & (s.base > 0); hp = on & np.isfinite(s.p)
    keep = {k: (w[k] > 0) for k in w}
    out["base_on_days"] = int(on.sum()); out["kept_pct"] = {k: R(100 * keep[k][on].mean(), 1) for k in w}
    be = (L + s.c) / (W + L)
    q = np.flatnonzero(hp); fin = q[np.isfinite(s.f[q])]; win = s.y[fin] == 1
    act = dict(n=len(fin), n_nonoverlap=len(fin) // 21, p=R(win.mean()), W=R(s.f[fin][win].mean()), L=R(-s.f[fin][~win].mean()), mean=R(s.f[fin].mean()))
    act["breakeven_p"] = R((act["L"] + s.c) / (act["W"] + act["L"])); act["skew_term"] = R(2 * act["p"] * (1 - act["p"]) * (act["W"] - act["L"]))
    act["shortcut_ev"] = R((2 * act["p"] - 1) * (act["p"] * act["W"] + (1 - act["p"]) * act["L"]))
    out["actual_21s_scored"] = act
    out["walk_forward_WL"] = {str(D.days[i]): dict(W=R(W[i]), L=R(L[i]), breakeven_p=R(be[i])) for i in q[[0, len(q) // 2, -1]]}
    out["breakeven_p_range"] = [R(np.nanmin(be[q])), R(np.nanmax(be[q]))]
    out["p_quantiles"] = [R(v) for v in np.quantile(s.p[q], (0, .05, .25, .5, .75, .95, 1))]
    # calibration and skill of p
    pp, yy = s.p[fin], s.y[fin]; base = np.array([s.y[t].mean() for t in (s.refit_map()[i] for i in fin)])
    lab = np.digitize(pp, [.35, .45, .5, .55, .65]); names = ["<.35", ".35-.45", ".45-.5", ".5-.55", ".55-.65", ">.65"]
    out["calibration"] = {names[k]: dict(n=int((lab == k).sum()), mean_p=R(pp[lab == k].mean()), won=R(yy[lab == k].mean()), mean_f21_pct=R(100 * s.f[fin][lab == k].mean(), 2)) for k in range(6) if (lab == k).any()}
    out["brier"] = dict(model=R(np.mean((pp - yy) ** 2)), past_base_rate=R(np.mean((base - yy) ** 2)), corr_p_f21=R(np.corrcoef(pp, s.f[fin])[0, 1]))
    # below 0.5: what the discarded base trades earned
    lo = fin[s.p[fin] < .5]
    out["days_p_below_half"] = dict(n=len(lo), won=R(s.y[lo].mean()), mean_f21_pct=R(100 * s.f[lo].mean(), 2), mean_next_ret_x_size_pct_yr=R(100 * 365 * (D.ret_exec[lo] * s.size[lo]).sum() / (s.i1 - s.i0), 2))
    # changed decisions (target weight) vs both references
    k21 = {i: m for m, i in enumerate(s.idx)}
    for ref in ("U3ML", "C"):
        ch = on & (keep["U3EV"] != keep[ref]); rows, ep, last = [], [], None
        for i in np.flatnonzero(ch):
            add = int(keep["U3EV"][i]) - int(keep[ref][i])
            if last is None or k21[i] - last[0] > 1 or last[1] != add: ep.append([i, i, add, 0, 0.0])
            last = (k21[i], add); ep[-1][1] = i; ep[-1][3] += 1
            g = add * s.size[i] * D.ret_exec[i]; ep[-1][4] += g
            rows.append([D.days[i], add, len(ep), R(s.p[i]), R(W[i]), R(L[i]), R(be[i]), R(s.size[i]), R(D.ret_exec[i], 5), R(g, 5), "" if np.isnan(s.f[i]) else R(s.f[i])])
        with open(os.path.join(HERE, "out", f"changed_days_{asset}_vs_{ref}.csv"), "w", newline="") as fh:
            cw = csv.writer(fh); cw.writerow("date direction(+1=re-entered,-1=dropped) episode p W L breakeven_p size next_ret contribution f21".split()); cw.writerows(rows)
        dn = d("U3EV", ref); hd = np.abs(res["U3EV"]["held"] - res[ref]["held"])[sl] > 1e-12
        out[f"changed_vs_{ref}"] = dict(days=len(rows), added=sum(r[1] > 0 for r in rows), dropped=sum(r[1] < 0 for r in rows), episodes=len(ep),
            gross_sum_pct=R(100 * sum(e[4] for e in ep), 2), winning_episodes=sum(e[4] > 0 for e in ep), held_diff_panel_days=int(hd.sum()),
            net_sum_pct=R(100 * dn.sum(), 2), cost_diff_pct=R(100 * (res["U3EV"]["cost"] - res[ref]["cost"])[sl].sum(), 2), fund_diff_pct=R(100 * (res["U3EV"]["fund"] - res[ref]["fund"])[sl].sum(), 2),
            episode_list=[dict(start=str(D.days[e[0]]), end=str(D.days[e[1]]), dir=e[2], days=e[3], gross_pct=R(100 * e[4], 2)) for e in ep])
    e = u3.episodes(res["C"]["held"][sl], res["C"]["net"][sl], res["C"]["valid"][sl]); held = res["C"]["held"][sl] > 1e-12
    st = np.flatnonzero(np.diff(np.r_[0, held.astype(int), 0]) == 1); en = np.flatnonzero(np.diff(np.r_[0, held.astype(int), 0]) == -1); ln = en - st
    ww = e > 0; pE, WE, LE = ww.mean(), e[ww].mean(), -e[~ww].mean()
    out["episodes_C"] = dict(n=len(e), win=R(pE), W=R(WE), L=R(LE), mean=R(e.mean()), shortcut=R((2 * pE - 1) * (pE * WE + (1 - pE) * LE)), breakeven_p=R(LE / (WE + LE)),
        length_days=dict(median=R(np.median(ln), 1), win_median=R(np.median(ln[ww]), 1), loss_median=R(np.median(ln[~ww]), 1), min=int(ln.min()), max=int(ln.max())))
    return out

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); O = {}
    for a in ("btc", "gold"):
        O[a] = asset_run(a); x2 = asset_run(a, 2.0, False); O[a]["cost_x2"] = x2
    json.dump(O, open(os.path.join(HERE, "out", "ev_rule.json"), "w"), indent=1, default=lambda o: o.item())
    for a in O:
        o = {k: v for k, v in O[a].items() if k not in ("metrics", "cost_x2", "sensitivity")}
        for k in ("changed_vs_U3ML", "changed_vs_C"): o[k] = {x: y for x, y in o[k].items() if x != "episode_list"}
        print("=====", a); print(json.dumps(o, default=lambda q: q.item()))
        for k, m in O[a]["metrics"].items(): print(k, m["total_pct"], m["cagr_pct"], m["sharpe"], m["maxdd_pct"], m["exposure"], m["cost_pct_yr"], m["funding_pct_yr"], O[a]["kept_pct"].get(k))
        for k, m in O[a]["sensitivity"].items(): print(k, m)
        print("x2", O[a]["cost_x2"]["tests"], {k: (m["total_pct"], m["sharpe"]) for k, m in O[a]["cost_x2"]["metrics"].items()})
