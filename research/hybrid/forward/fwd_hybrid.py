#!/usr/bin/env python3
"""FWD-HYB forward paper log for Hybrid MINT (research/hybrid/forward/FWD_HYB_PREREG.md). PAPER ONLY.

  python3 research/hybrid/forward/fwd_hybrid.py launch     # day 3, once: write LAUNCH.md (hashes, dates, components)
  python3 research/hybrid/forward/fwd_hybrid.py run        # daily: append decision-journal rows (before outcomes exist)
  python3 research/hybrid/forward/fwd_hybrid.py evaluate   # outcomes from prices -> out/ (descriptive until 52 weeks)

Wraps the hybrid decision layer (research/hybrid/engine/hybrid.py) unchanged. Data path = SH shadow (research/v3/shadow/
shadow.py): fresh Yahoo/FRED/CFTC/Kalshi into a scratch PIT store, sim.Data(holdout=True); range-HAR coefficients and
release/shock calendars extended forward exactly as in SH-2. Holdout/gap rows (2025-07-01 .. launch eve) never enter a
fit, the skill gate, or the drawdown brake. A component with no forward value contributes 0 (standardised feature 0).
"""
import os, sys, csv, json, math, hashlib, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("research/timemachine", "research/timemachine/data", "research/v2/p1", "research/v2/p2", "research/v3/unified",
          "research/v3/shadow", "research/hybrid/engine"):
    sys.path.insert(0, os.path.join(ROOT, p))
import shadow as SH  # noqa: E402

UTC = dt.timezone.utc
LAUNCH_FILE = os.path.join(HERE, "LAUNCH.md")
LAUNCH_JSON = os.path.join(HERE, "launch.json")
LOG = os.path.join(HERE, "log", "journal.csv")
OUT = os.path.join(HERE, "out")
PARAMS = os.path.join(ROOT, "research", "hybrid", "engine", "out")
DEV_END = dt.date(2025, 6, 30)
CAPITAL = 10000.0
FIELDS = ["date", "model", "asset", "position", "base", "p_up", "mu_r", "e_net", "abstain", "gate_open", "reason",
          "contrib", "available_inputs", "params_version", "rule_change", "backfilled", "run_at", "rules_hash"]
TEST_END = None
if os.environ.get("FWD_TEST_START"):  # dry-run only, development dates only (never >= 2025-07-01)
    LOG, OUT = "/tmp/fwd_hyb_test_journal.csv", "/tmp/fwd_hyb_test_out"
    TEST_END = dt.date.fromisoformat(os.environ.get("FWD_TEST_END", "2025-06-30"))
    assert TEST_END <= dt.date(2025, 6, 30) and dt.date.fromisoformat(os.environ["FWD_TEST_START"]) <= TEST_END


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def rules_hash():
    h = hashlib.sha256()
    for f in ("research/hybrid/forward/fwd_hybrid.py", "research/hybrid/forward/FWD_HYB_PREREG.md",
              "research/hybrid/engine/hybrid.py", "research/v3/shadow/shadow.py", "research/v3/unified/u3.py",
              "research/timemachine/sim.py"):
        h.update(open(os.path.join(ROOT, f), "rb").read())
    return h.hexdigest()[:16]


def launch_info():
    if os.environ.get("FWD_TEST_START"):
        s = dt.date.fromisoformat(os.environ["FWD_TEST_START"])
        return dict(first_decision=s.isoformat(), gap_end=(s - dt.timedelta(days=1)).isoformat(), rules_hash=rules_hash(), test=True,
                    nominated=json.load(open(os.path.join(PARAMS, "nomination.json"))), params_dir="/tmp/fwd_hyb_test_params")
    return json.load(open(LAUNCH_JSON))


# ---------------------------------------------------------------- forward panel + hybrid features
def forward_panel(asset, end):
    import phase2, common as C, shock as S
    import hybrid as HY
    SH.fresh_store()
    D = SH.build(asset, end)
    if asset == "btc":
        hvol, _ = SH.range_har_panel(D)
        phase2.v2_session_variance = lambda a, terms: (None, None)
        phase2.panel_vol = lambda D_, a, h, s: hvol
    ev = SH.all_events()
    rows = SH.shock_rows(ev)
    C.event_days, S.build_events = (lambda: ev), (lambda a: rows)
    F, hv = HY.features(D)
    return D, F, hv


def hi_vol_flags(D):
    import u3
    ev = u3.ewma_vol(D)
    med = np.array([np.nanmedian(ev[max(0, j - 365):j + 1]) for j in range(len(ev))])
    return (ev > med).astype(int)


def to_np(P):
    Q = dict(mu=np.array(P["mu"]), sd=np.array(P["sd"]), w=np.array(P["w"]), wl=np.array(P["wl"]))
    if P.get("reg"):
        Q["reg"] = {int(g): to_np(v) for g, v in P["reg"].items()}
    return Q


def to_json(P):
    out = dict(mu=[float(v) for v in P["mu"]], sd=[float(v) for v in P["sd"]], w=[float(v) for v in P["w"]],
               wl=[float(v) for v in P["wl"]], lam=float(P.get("lam", 0)), n=int(P.get("n", 0)))
    if P.get("reg"):
        out["reg"] = {str(g): to_json(v) for g, v in P["reg"].items()}
    return out


def fit_mode(X, z, up, rows, mode, hi, D, i):
    """One fit exactly as hybrid.walk does for `mode` (frozen/quarterly: pooled; regime: + vol-regime stacks; adaptive:
    time-decayed rows)."""
    import hybrid as HY
    if mode == "adaptive":
        age = np.array([(D.days[i] - d).days for d in D.days], float)
        return HY.fit_stack(X, z, up, rows, wt=0.5 ** (age / 730.0))
    P = HY.fit_stack(X, z, up, rows)
    if mode == "regime":
        P["reg"] = {}
        for g in (0, 1):
            rr = rows[hi[rows] == g]
            if len(rr) >= 250:
                P["reg"][g] = HY.fit_stack(X, z, up, rr, prior=np.r_[P["w"][0], P["w"][1:] * P["sd"] / P["sd"]])
    return P


def design(D, F, names):
    n = len(D.days)
    return np.column_stack([F[k][1] if k in F else np.full(n, np.nan) for k in names])


def series(D, F, names, P0, mode, gap_end, first, learn):
    """Per-day mu_z, p_up, contrib from launch params; if learn, refit at each new quarter (month for adaptive) on
    development + forward rows whose outcome is known (holdout/gap rows excluded)."""
    import hybrid as HY
    n = len(D.days)
    X = design(D, F, names)
    z, f, sig, known = HY.targets(D)
    up = (f > 0).astype(float)
    ok = D.decide & np.isfinite(z) & ~excluded(D, gap_end) & ~matures_in_holdout(D, known)
    hi = hi_vol_flags(D)
    P = to_np(P0)
    mu_z, p_up, con = np.full(n, np.nan), np.full(n, np.nan), np.zeros((n, len(names)))
    version, versions, last = "launch", {}, None
    for i in np.flatnonzero(D.decide):
        d = D.days[i]
        if learn and d >= first:
            key = (d.year, d.month) if mode == "adaptive" else (d.year, (d.month - 1) // 3)
            if last is not None and key != last:
                rows = np.flatnonzero(ok & (known <= i))
                if len(rows) >= HY.MIN_ROWS:
                    P = fit_mode(X, z, up, rows, mode, hi, D, i)
                    version = f"refit {d}"
            last = key
        versions[i] = version
        PP = P.get("reg", {}).get(int(hi[i]), P) if mode == "regime" else P
        mu_z[i], p_up[i], con[i] = HY.predict(PP, X[i])
    return mu_z, p_up, con, versions


def excluded(D, gap_end):
    g0, g1 = dt.date(2025, 7, 1), dt.date.fromisoformat(gap_end)
    return np.array([g0 <= d <= g1 for d in D.days])


def matures_in_holdout(D, known):
    """Development decisions whose outcome is only known after DEV_END (amendment 23 Dec 2026): never used."""
    i_dev = max(i for i, d in enumerate(D.days) if d <= DEV_END)
    return np.array([d <= DEV_END for d in D.days]) & (known > i_dev)


def dev_oos(D, asset, variant):
    """The variant's out-of-sample development record (hybrid walk journal_<asset>_<variant>.csv): mu_z per day.
    Launch parameters are fitted on all development rows, so their own dev predictions are in-sample and must not
    feed the skill gate."""
    import hybrid as HY
    z, f, sig, known = HY.targets(D)
    j = {d.isoformat(): i for i, d in enumerate(D.days)}
    out = np.full(len(D.days), np.nan)
    for r in csv.DictReader(open(os.path.join(PARAMS, f"journal_{asset}_{variant}.csv"))):
        i = j.get(r["date"])
        if i is not None and r["mu_r"] not in ("", None) and dt.date.fromisoformat(r["date"]) <= DEV_END and sig[i] > 0:
            out[i] = float(r["mu_r"]) / sig[i]
    return out


def decide_all(D, F, hvol, mu_z, p_up, gap_end, first, variant):
    """Skill gate + hybrid.positions with holdout/gap outcomes hidden and equity (brake) starting at the first decision."""
    import hybrid as HY
    z, f, sig, known = HY.targets(D)
    dev = np.array([d <= DEV_END for d in D.days])
    hist = dev_oos(D, D.asset, variant)
    gate_mu = np.where(dev, hist, np.where(excluded(D, gap_end), np.nan, mu_z))  # never holdout/gap, never in-sample dev
    gate_mu = np.where(matures_in_holdout(D, known), np.nan, gate_mu)
    S = dict(mu_z=gate_mu, sig=sig)
    gate = HY.skill_gate(D, S)
    S = dict(mu_z=mu_z, sig=sig)
    ret = D.ret_exec.copy()
    D.ret_exec = np.where(np.array([d < first for d in D.days]), 0.0, ret)  # brake equity starts at launch
    try:
        w, mu_r = HY.positions(D, S, hvol, gate=gate)
    finally:
        D.ret_exec = ret
    return w, mu_r, gate


# ---------------------------------------------------------------- commands
def cmd_launch():
    """Freeze: fit launch params on development rows only (hybrid.fit_stack, as in hybrid.walk), record hashes.
    First decision = next 00:00 UTC."""
    import hybrid as HY
    now = dt.datetime.now(UTC)
    test = bool(os.environ.get("FWD_TEST_START"))
    first = dt.date.fromisoformat(os.environ["FWD_TEST_START"]) if test else (now + dt.timedelta(days=1)).date()
    nom = json.load(open(os.path.join(PARAMS, "nomination.json")))
    pdir = launch_info()["params_dir"] if test else os.path.join(HERE, "params")
    os.makedirs(pdir, exist_ok=True)
    info = dict(launched=now.isoformat(timespec="seconds"), first_decision=first.isoformat(),
                gap_end=(first - dt.timedelta(days=1)).isoformat(), verdict=(first + dt.timedelta(days=364)).isoformat(),
                nominated=nom, nomination_source="research/hybrid/engine/out/nomination.json (HYB-1 gate G2)", assets={})
    for a in ("btc", "gold"):
        D, F, hvol = forward_panel(a, now.date() if not test else dt.date(2025, 6, 30))
        names = json.load(open(os.path.join(PARAMS, f"params_{a}_HYBF.json")))["names"]
        X = design(D, F, names)
        z, f, sig, known = HY.targets(D)
        up = (f > 0).astype(float)
        i_dev = max(i for i, d in enumerate(D.days) if d <= DEV_END)
        rows = np.flatnonzero(D.decide & np.isfinite(z) & (known <= i_dev))
        hi = hi_vol_flags(D)
        mode = {"HYBF": "frozen", "HYB": "quarterly", "REGIME": "regime", "ADAPT": "adaptive"}.get(nom[a], "frozen")
        Pf = fit_mode(X, z, up, rows, "frozen", hi, D, i_dev)
        json.dump(dict(names=names, **to_json(Pf)), open(os.path.join(pdir, f"{a}_HYBF.json"), "w"), indent=1)
        ent = dict(missing_features=[k for k in names if k not in F], train_rows=int(len(rows)), mode_HYB=mode,
                   HYBF=sha(os.path.join(pdir, f"{a}_HYBF.json")))
        if mode != "frozen":
            Pl = fit_mode(X, z, up, rows, mode, hi, D, i_dev)
            json.dump(dict(names=names, **to_json(Pl)), open(os.path.join(pdir, f"{a}_HYB.json"), "w"), indent=1)
            ent["HYB"] = sha(os.path.join(pdir, f"{a}_HYB.json"))
        info["assets"][a] = ent
    info["rules_hash"] = rules_hash()
    if test:
        print(json.dumps(info, indent=1)); return
    info["params_dir"] = os.path.relpath(pdir, ROOT)
    json.dump(info, open(LAUNCH_JSON, "w"), indent=1)
    with open(LAUNCH_FILE, "w") as fh:
        fh.write("# FWD-HYB launch record (section 7 of the pre-registration)\n\n```\n" + json.dumps(info, indent=1) + "\n```\n")
    print(json.dumps(info, indent=1))


def cmd_run():
    now = dt.datetime.now(UTC)
    today = now.date()
    L = launch_info()
    rh = rules_hash()
    if rh != L["rules_hash"]:
        print(f"RULES CHANGED: hash {rh} != launch {L['rules_hash']}. FWD-HYB halted (prereg section 6)."); sys.exit(2)
    first = dt.date.fromisoformat(L["first_decision"])
    done = {(r["date"], r["asset"], r["model"]) for r in csv.DictReader(open(LOG))} if os.path.exists(LOG) else set()
    import u3, sim
    new = []
    for asset in ("btc", "gold"):
        D, F, hvol = forward_panel(asset, today)
        pdir = L["params_dir"] if os.path.isabs(L["params_dir"]) else os.path.join(ROOT, L["params_dir"])
        P = json.load(open(os.path.join(pdir, f"{asset}_HYBF.json")))
        avail = {k: (str(D.days[np.flatnonzero(np.isfinite(F[k][1]))[-1]]) if np.isfinite(F[k][1]).any() else "none") for k in P["names"] if k in F}
        missing = [k for k in P["names"] if k not in F]
        muF, pF, cF, _ = series(D, F, P["names"], P, "frozen", L["gap_end"], first, learn=False)
        wF, mrF, gF = decide_all(D, F, hvol, muF, pF, L["gap_end"], first, "HYBF")
        models = {"HYBF": (wF, mrF, gF, pF, cF, {})}
        nom = L["nominated"][asset] if isinstance(L["nominated"], dict) else L["nominated"]
        mode = {"HYB": "quarterly", "REGIME": "regime", "ADAPT": "adaptive"}.get(nom)
        if mode:  # nominated learning variant = HYB; frozen nomination -> HYBF is the nominated model
            PL = json.load(open(os.path.join(pdir, f"{asset}_HYB.json")))
            muL, pL, cL, ver = series(D, F, PL["names"], PL, mode, L["gap_end"], first, learn=True)
            wL, mrL, gL = decide_all(D, F, hvol, muL, pL, L["gap_end"], first, nom)
            models["HYB"] = (wL, mrL, gL, pL, cL, ver)
        base = u3.base_signal(D)
        qnt = base * np.nan_to_num(sim.vol_scale(D, u3.TARGET[asset]))
        c = 2 * (D.cfg["fee"] + D.cfg["slip"])
        for i, d in enumerate(D.days):
            if d < first or d > (TEST_END or today) or not D.decide[i]:
                continue
            bf = int(d < today)
            for m, (w, mr, g, p, con, ver) in models.items():
                if (d.isoformat(), asset, m) in done:
                    continue
                top = sorted(zip(P["names"], con[i]), key=lambda t: -abs(t[1]))[:5]
                reason = ("stack override allowed (skill gate open)" if g[i] else "skill gate closed: quant base rule") + \
                         (f"; base {'long' if base[i] > 0 else 'flat'}; mu_r {mr[i]:+.4f} vs cost {c:.4f}" if np.isfinite(mr[i]) else "")
                prev = ver.get(i - 1, "launch") if ver else "launch"
                new.append(dict(date=d.isoformat(), model=m, asset=asset, position=round(float(w[i]), 6), base=int(base[i] > 0),
                                p_up=round(float(p[i]), 4) if np.isfinite(p[i]) else "", mu_r=round(float(mr[i]), 6) if np.isfinite(mr[i]) else "",
                                e_net=round(float(abs(mr[i]) - c), 6) if np.isfinite(mr[i]) else "", abstain=int(w[i] == 0),
                                gate_open=int(g[i]), reason=reason, contrib=";".join(f"{k}:{v:+.3f}" for k, v in top),
                                available_inputs=json.dumps(dict(last_value=avail, missing=missing))[:2000],
                                params_version=ver.get(i, "launch") if ver else "launch",
                                rule_change=int(bool(ver) and ver.get(i) != prev), backfilled=bf,
                                run_at=now.isoformat(timespec="seconds"), rules_hash=rh))
            for m, w in (("QNT", qnt), ("BH", np.ones(len(D.days)))):
                if (d.isoformat(), asset, m) not in done:
                    new.append(dict(date=d.isoformat(), model=m, asset=asset, position=round(float(w[i]), 6), base=int(base[i] > 0),
                                    p_up="", mu_r="", e_net="", abstain=int(w[i] == 0), gate_open="", reason="benchmark", contrib="",
                                    available_inputs="", params_version="", rule_change=0, backfilled=bf,
                                    run_at=now.isoformat(timespec="seconds"), rules_hash=rh))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    first_write = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as fh:
        wr = csv.DictWriter(fh, FIELDS)
        if first_write:
            wr.writeheader()
        wr.writerows(new)
    print(f"appended {len(new)} rows")
    for r in new[-12:]:
        print(f"  {r['date']} {r['asset']:4s} {r['model']:4s} pos={r['position']} p_up={r['p_up']} gate={r['gate_open']} {r['reason'][:70]}")


def cmd_evaluate():
    import sim, u3, common as C
    if not os.path.exists(LOG):
        print("no decisions yet"); return
    L = launch_info()
    first = dt.date.fromisoformat(L["first_decision"])
    log = list(csv.DictReader(open(LOG)))
    today = dt.datetime.now(UTC).date()
    SH.fresh_store()
    res = {}
    for asset in ("btc", "gold"):
        D = SH.build(asset, today)
        i0 = next((i for i, d in enumerate(D.days) if d >= first), None)
        if i0 is None:
            continue
        nets = {}
        for m in sorted({r["model"] for r in log if r["asset"] == asset}):
            w = np.zeros(len(D.days))
            pos = {r["date"]: float(r["position"]) for r in log if r["asset"] == asset and r["model"] == m}
            last = 0.0
            for i, d in enumerate(D.days):
                if d >= first:
                    last = pos.get(d.isoformat(), last)
                    w[i] = last
            r_ = sim.run(D, w, m, band=0.1)
            nets[m] = r_["net"][i0:][r_["valid"][i0:]]
        out = {}
        for m, x in nets.items():
            eq = CAPITAL * np.cumprod(1 + x) if len(x) else np.array([CAPITAL])
            out[m] = dict(days=int(len(x)), equity=round(float(eq[-1]), 2), total_pct=round((eq[-1] / CAPITAL - 1) * 100, 2),
                          maxdd_pct=round(float((eq / np.maximum.accumulate(eq) - 1).min()) * 100, 2) if len(x) else 0.0)
        for a_, b_ in (("HYB", "QNT"), ("HYBF", "QNT"), ("HYB", "HYBF")):
            if a_ in nets and b_ in nets and len(nets[a_]) >= 20:
                n = min(len(nets[a_]), len(nets[b_]))
                p, mm, ci = C.block_boot_p(nets[a_][:n] - nets[b_][:n], 21, seed=20261225, nb=2000)
                out[f"{a_}-{b_}"] = dict(n=n, mean_ann_pct=round(mm * 365 * 100, 2), ci90_ann_pct=[round(v * 365 * 100, 2) for v in ci], p_one_sided=round(p, 4))
        f5 = u3.fwd_returns(D, 5)
        j = {d.isoformat(): i for i, d in enumerate(D.days)}
        for m in ("HYB", "HYBF"):
            pr = [(float(r["p_up"]), f5[j[r["date"]]]) for r in log if r["asset"] == asset and r["model"] == m and r["p_up"] and r["date"] in j]
            pr = [(p, y) for p, y in pr if np.isfinite(y) and y != 0]
            if len(pr) >= 20:
                p_, y_ = np.array([a for a, _ in pr]), np.array([float(b > 0) for _, b in pr])
                out[f"{m}_calibration"] = dict(n=len(pr), hit_pct=round(100 * float(((p_ > 0.5) == (y_ > 0.5)).mean()), 1),
                                               brier=round(float(np.mean((p_ - y_) ** 2)), 4))
        res[asset] = out
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(as_of=today.isoformat(), descriptive_until=L.get("verdict"), results=res), open(os.path.join(OUT, "evaluation.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"launch": cmd_launch, "run": cmd_run, "evaluate": cmd_evaluate}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
