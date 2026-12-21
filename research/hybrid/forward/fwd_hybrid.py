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
if os.environ.get("FWD_TEST_START"):  # dry-run only: never used by the scheduled run
    LOG, OUT = "/tmp/fwd_hyb_test_journal.csv", "/tmp/fwd_hyb_test_out"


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
        return dict(first_decision=s.isoformat(), gap_end=(s - dt.timedelta(days=1)).isoformat(), rules_hash=rules_hash(), test=True, nominated=os.environ.get("FWD_NOMINATED", "frozen"))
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


def stack_series(D, F, P):
    """mu_z, p_up, contrib per day from params P (names missing in F -> NaN -> standardised 0)."""
    import hybrid as HY
    n = len(D.days)
    X = np.column_stack([F[k][1] if k in F else np.full(n, np.nan) for k in P["names"]])
    Pn = dict(mu=np.array(P["mu"]), sd=np.array(P["sd"]), w=np.array(P["w"]), wl=np.array(P["wl"]))
    mu_z, p_up, con = np.full(n, np.nan), np.full(n, np.nan), np.zeros((n, len(P["names"])))
    for i in np.flatnonzero(D.decide):
        mu_z[i], p_up[i], con[i] = HY.predict(Pn, X[i])
    return mu_z, p_up, con, X


def excluded(D, gap_end):
    g0, g1 = dt.date(2025, 7, 1), dt.date.fromisoformat(gap_end)
    return np.array([g0 <= d <= g1 for d in D.days])


def learning_series(D, F, P0, gap_end, first):
    """HYB forward learning: params P0 at launch; quarterly refit (hybrid.fit_stack) on dev + forward rows only."""
    import hybrid as HY
    n = len(D.days)
    names = P0["names"]
    X = np.column_stack([F[k][1] if k in F else np.full(n, np.nan) for k in names])
    z, f, sig, known = HY.targets(D)
    up = (f > 0).astype(float)
    ok = D.decide & np.isfinite(z) & ~excluded(D, gap_end)
    P = dict(mu=np.array(P0["mu"]), sd=np.array(P0["sd"]), w=np.array(P0["w"]), wl=np.array(P0["wl"]))
    mu_z, p_up, con = np.full(n, np.nan), np.full(n, np.nan), np.zeros((n, len(names)))
    version, versions, last = "launch", {}, None
    for i in np.flatnonzero(D.decide):
        d = D.days[i]
        if d >= first:
            key = (d.year, (d.month - 1) // 3)
            if last is not None and key != last:
                rows = np.flatnonzero(ok & (known <= i))
                if len(rows) >= HY.MIN_ROWS:
                    P = HY.fit_stack(X, z, up, rows)
                    version = f"refit {d}"
            last = key
        versions[i] = version
        mu_z[i], p_up[i], con[i] = HY.predict(P, X[i])
    return mu_z, p_up, con, versions


def dev_oos(D, asset):
    """The stack's out-of-sample development record (hybrid quarterly walk, journal_<asset>_HYB.csv): mu_z per day.
    Launch parameters are fitted on all development rows, so their own dev predictions are in-sample and must not
    feed the skill gate."""
    import hybrid as HY
    z, f, sig, known = HY.targets(D)
    j = {d.isoformat(): i for i, d in enumerate(D.days)}
    out = np.full(len(D.days), np.nan)
    for r in csv.DictReader(open(os.path.join(PARAMS, f"journal_{asset}_HYB.csv"))):
        i = j.get(r["date"])
        if i is not None and r["mu_r"] not in ("", None) and dt.date.fromisoformat(r["date"]) <= DEV_END and sig[i] > 0:
            out[i] = float(r["mu_r"]) / sig[i]
    return out


def decide_all(D, F, hvol, mu_z, p_up, gap_end, first):
    """Skill gate + hybrid.positions with holdout/gap outcomes hidden and equity (brake) starting at the first decision."""
    import hybrid as HY
    z, f, sig, known = HY.targets(D)
    dev = np.array([d <= DEV_END for d in D.days])
    hist = dev_oos(D, D.asset)
    gate_mu = np.where(dev, hist, np.where(excluded(D, gap_end), np.nan, mu_z))  # never holdout/gap, never in-sample dev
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
    """Day 3: freeze. Records hashes and the component list; first decision = next 00:00 UTC."""
    now = dt.datetime.now(UTC)
    first = (now + dt.timedelta(days=1)).date()
    comps = {}
    for a in ("btc", "gold"):
        P = json.load(open(os.path.join(PARAMS, f"params_{a}_HYB.json")))
        comps[a] = dict(names=P["names"], params_HYB=sha(os.path.join(PARAMS, f"params_{a}_HYB.json")),
                        params_HYBF=sha(os.path.join(PARAMS, f"params_{a}_HYBF.json")))
    nominated = os.environ.get("FWD_NOMINATED", "frozen")  # set from HYB-1 gate G2 by rule; "frozen" if none passes
    info = dict(launched=now.isoformat(timespec="seconds"), first_decision=first.isoformat(),
                gap_end=(first - dt.timedelta(days=1)).isoformat(), verdict=(first + dt.timedelta(days=364)).isoformat(),
                nominated=nominated, rules_hash=rules_hash(), components=comps)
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
    done = {(r["date"], r["model"]) for r in csv.DictReader(open(LOG))} if os.path.exists(LOG) else set()
    import u3, sim
    new = []
    for asset in ("btc", "gold"):
        D, F, hvol = forward_panel(asset, today)
        P = json.load(open(os.path.join(PARAMS, f"params_{asset}_HYB.json")))
        avail = {k: (str(D.days[np.flatnonzero(np.isfinite(F[k][1]))[-1]]) if np.isfinite(F[k][1]).any() else "none") for k in P["names"] if k in F}
        missing = [k for k in P["names"] if k not in F]
        muF, pF, cF, _ = stack_series(D, F, P)
        wF, mrF, gF = decide_all(D, F, hvol, muF, pF, L["gap_end"], first)
        models = {"HYBF": (wF, mrF, gF, pF, cF, {})}
        if L.get("nominated", "frozen") != "frozen":
            muL, pL, cL, ver = learning_series(D, F, P, L["gap_end"], first)
            wL, mrL, gL = decide_all(D, F, hvol, muL, pL, L["gap_end"], first)
            models["HYB"] = (wL, mrL, gL, pL, cL, ver)
        base = u3.base_signal(D)
        qnt = base * np.nan_to_num(sim.vol_scale(D, u3.TARGET[asset]))
        c = 2 * (D.cfg["fee"] + D.cfg["slip"])
        for i, d in enumerate(D.days):
            if d < first or d > today or not D.decide[i]:
                continue
            bf = int(d < today)
            for m, (w, mr, g, p, con, ver) in models.items():
                if (d.isoformat(), m) in done:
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
                if (d.isoformat(), m) not in done:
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
