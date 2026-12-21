#!/usr/bin/env python3
"""HYB-1 final evaluation (PREREG_HYB1.md gates G1-G5, SPEC.md amendments 1-8).

python3 research/hybrid/engine/final_eval.py  ->  research/hybrid/engine/out/final_<asset>.json, out/nomination.json
Development period only (2020-01-01 .. 2025-06-30). The holdout is never read (sim.Data raises on it).
"""
import os, sys, json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hybrid as Hy  # noqa: E402
import u3, sim, phase2  # noqa: E402
from export_replay import GROUPS, group_of  # noqa: E402

OUT = Hy.OUT
MODES = {"HYB": "quarterly", "ADAPT": "adaptive", "REGIME": "regime", "HYBF": "frozen"}


def boot(d, seed=20261221):
    return u3.paired_boot(d, seed)


def nominate(gates):
    best, est = "HYBF", -1e9
    for v in ("HYB", "ADAPT", "REGIME", "CC"):
        g = gates.get(f"G2_{v}_vs_HYBF")
        if g and g["ci90"][0] > 0 and g["mean"] > est:
            best, est = v, g["mean"]
    return best


def slope_ci(D, p, mask, seed=1, nb=1000, block=21):
    f = u3.fwd_returns(D, Hy.H)
    ok = mask & D.decide & np.isfinite(f) & (f != 0) & np.isfinite(p)
    x, y = p[ok], (f[ok] > 0).astype(float)
    if x.std() == 0:
        return [float("nan"), float("nan")]
    rng = np.random.default_rng(seed)
    n, out = len(x), []
    for _ in range(nb):
        idx = np.concatenate([np.arange(s, min(s + block, n)) for s in rng.integers(0, n, n // block + 1)])[:n]
        xb, yb = x[idx], y[idx]
        if xb.std() > 0:
            out.append(np.polyfit(xb - xb.mean(), yb, 1)[0])
    return [round(float(np.quantile(out, 0.05)), 2), round(float(np.quantile(out, 0.95)), 2)]


def long_hit(D, w, mask):
    """Position-implied direction: share of 5-session windows that rose when the model was long, vs all windows."""
    f = u3.fwd_returns(D, Hy.H)
    ok = mask & D.decide & np.isfinite(f) & (f != 0)
    lg = ok & (np.nan_to_num(w) > 0.05)
    return dict(n_long_days=int(lg.sum()), up_when_long_pct=round(100 * float((f[lg] > 0).mean()), 1) if lg.any() else None,
                up_all_days_pct=round(100 * float((f[ok] > 0).mean()), 1))


def main():
    nomination, finals = {}, {}
    for a in ("btc", "gold"):
        out = Hy.run_asset(a)
        C = Hy.CTX[a]
        D, F, S, W, res, hvol, reg = C["D"], C["F"], C["S"], C["W"], C["res"], C["hvol"], C["reg"]
        Ff, _ = Hy.features(D, frozen_components=True)
        mask = u3.dev_mask(D)
        i0, i1 = phase2.window(D)
        nom = nominate(out["gates"])
        nomination[a] = nom
        # G1 nominated vs QNT
        g1 = boot((res[nom]["net"] - res["QNT"]["net"])[i0:i1] * 365)
        sh_n, sh_q = out["metrics"][nom]["sharpe"], out["metrics"]["QNT"]["sharpe"]
        G = {"G1": dict(**g1, sharpe_nom=sh_n, sharpe_qnt=sh_q, passed=bool(g1["ci90"][0] > 0 and sh_n > sh_q))}
        # G4 calibration (CC has no p_up of its own: its champion's HYBF/HYB p are reported; HYBF used)
        pv = nom if nom in S else "HYBF"
        ds = out["direction"][pv]
        sci = slope_ci(D, S[pv]["p_up"], mask)
        G["G4"] = dict(variant=pv, brier_skill=ds["brier_skill"], calib_slope=ds["calib_slope"], slope_ci90=sci,
                       passed=bool(ds["brier_skill"] >= 0 and sci[0] <= 1 <= sci[1]))
        # G5 drawdown
        dd_n, dd_q = out["metrics"][nom]["maxdd_pct"], out["metrics"]["QNT"]["maxdd_pct"]
        G["G5"] = dict(maxdd_nom=dd_n, maxdd_qnt=dd_q, passed=bool(dd_n >= dd_q - 5))
        G["holdout_candidate"] = bool(G["G1"]["passed"] and G["G4"]["passed"] and G["G5"]["passed"])
        # deflated Sharpe (>= 650 configurations), variance of daily Sharpe across this run's variants
        srs = [r["net"][i0:i1].mean() / r["net"][i0:i1].std() for k, r in res.items() if r["net"][i0:i1].std() > 0]
        G["deflated_sharpe"] = u3.deflated_sharpe(res[nom]["net"][i0:i1], float(np.var(srs)), n_trials=650)
        # G3 ablation: refit the nominated variant without each component group
        base_v = nom if nom in MODES else "HYBF"
        Fv = Ff if base_v == "HYBF" else F
        names = list(Fv)
        abl = {}
        for gid, gname, gcat, plain, pre in GROUPS:
            drop = [k for k in names if group_of(k) == gid]
            if not drop:
                continue
            keep = [k for k in names if k not in drop]
            s = Hy.walk(D, Fv, keep, MODES[base_v])
            w, _ = Hy.positions(D, s, hvol, gate=Hy.skill_gate(D, s))
            r = sim.run(D, w, gname, band=0.1)
            d = (res[base_v]["net"] - r["net"])[i0:i1] * 365  # + = component helped
            b = boot(d)
            verdict = "improved" if b["ci90"][0] > 0 else "damaged" if b["ci90"][1] < 0 else "no effect"
            dsk = Hy.direction_stats(D, s["p_up"], mask)["brier_skill"]
            abl[gid] = dict(name=gname, category=gcat, features=len(drop), effect_ann=round(b["mean"], 4), ci90=[round(c, 4) for c in b["ci90"]],
                            verdict=verdict, brier_skill_without=dsk, gate_open_without_pct=round(100 * float(Hy.skill_gate(D, s)[mask & D.decide].mean()), 1))
        G["G3_ablation"] = abl
        # comparison-table extras
        hits = {k: long_hit(D, W[k][0], mask) for k in ("ORIG", "QNT", nom, "HYBF", "BH") if k in W}
        finals[a] = dict(nominated=nom, gates_prereg=G, gates_run=out["gates"], metrics=out["metrics"], direction=out["direction"],
                         gate_open_pct=out["gate_open_pct"], long_hit=hits, cc_switches=out.get("cc_switches"),
                         n_features=len(F), feature_groups={g[0]: sum(group_of(k) == g[0] for k in F) for g in GROUPS})
        json.dump(finals[a], open(os.path.join(OUT, f"final_{a}.json"), "w"), indent=1, default=float)
        Hy.save_params(S[pv], a, "NOMINATED")
        print(a, "nominated", nom, json.dumps({k: v for k, v in G.items() if k != "G3_ablation"}, default=float))
        for gid, v in abl.items():
            print("  ", a, gid, v["verdict"], v["effect_ann"], v["ci90"])
    json.dump(nomination, open(os.path.join(OUT, "nomination.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
