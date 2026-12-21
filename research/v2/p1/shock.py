#!/usr/bin/env python3
"""V2-P1 Tracks D and M: shock classification by cross-market reaction (PHASE1_PREREG.md sections 1-3 and 6).
Run: python3 research/v2/p1/shock.py -> research/v2/p1/out/shock.json. Development data only (< 2025-07-01).
Needs y_spx_lh, f_dgs2_lh and the e_*_release calendars in the PIT store (Phase 1 ingestion)."""
import os, sys, json, math, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import vol as V  # noqa: E402

OUT = os.path.join(C.HERE, "out")
NEED = ["y_spx_lh", "f_dgs2_lh", "e_fomc_release", "e_cpi_release", "e_nfp_release"]
PRIOR = {"gold": {"hawkish": -1, "growth": -1, "dovish": +1, "riskoff": +1},
         "btc": {"hawkish": -1, "growth": +1, "dovish": +1, "riskoff": -1}}
HALVES = {"gold": (dt.date(2013, 1, 1),), "btc": (dt.date(2020, 1, 1),)}
START = {"gold": dt.date(2000, 8, 30), "btc": dt.date(2015, 1, 1)}


class Seq:
    """Ordered daily series with O(1) 'value on d' and 'previous value before d'."""
    def __init__(self, m):
        self.d = sorted(m); self.v = [m[x] for x in self.d]; self.ix = {x: i for i, x in enumerate(self.d)}

    def change(self, d, log=False):
        i = self.ix.get(d)
        if i is None or i == 0:
            return None
        a, b = self.v[i - 1], self.v[i]
        return math.log(b / a) if log else b - a


def classify(dy2_bp, r_spx):
    if dy2_bp is None or r_spx is None or abs(dy2_bp) < 1.0 or abs(r_spx) < 0.0010:
        return "unclassified"
    if dy2_bp > 0:
        return "hawkish" if r_spx < 0 else "growth"
    return "dovish" if r_spx > 0 else "riskoff"


def build_events(asset):
    ev = C.event_days()
    spx = Seq({d: v["close"] for d, v in C.daily("y_spx_lh").items()})
    y2 = Seq(C.value_series("f_dgs2_lh"))
    ry = Seq(C.value_series("f_dfii10_lh"))
    dxy = Seq({d: v["close"] for d, v in C.daily("y_dxy_lh").items()})
    if asset == "gold":
        px = Seq({d: v["close"] for d, v in C.daily("y_gold_fut_lh").items()})
    else:
        px = Seq({d: v["close"] for d, v in C.daily("y_btc").items()})
    days, r, _ = V.prices(asset)
    fb = V.walk_forward(V.har_design(np.abs(r)), np.abs(r), np.isfinite(V.har_design(np.abs(r))).all(1))
    hvar = {d: (max(f, 1e-4) ** 2 * math.pi / 2) for d, f in zip(days, fb) if np.isfinite(f)}
    lr = dict(zip(days, r))
    rows = []
    for d in sorted(ev):
        if d < START[asset]:
            continue
        dy2 = y2.change(d); rs = spx.change(d, log=True)
        cls = classify(None if dy2 is None else dy2 * 100, rs)
        if asset == "gold":
            if d not in px.ix:
                continue
            i0 = px.ix[d]
            ie = i0 + 1  # entry: close of the first session after D
        else:
            e = d + dt.timedelta(days=1)  # close of UTC day D+1 = 00:00 UTC D+2
            if e not in px.ix:
                continue
            i0, ie = px.ix[d], px.ix[e]
        if ie + 5 >= len(px.d) or i0 < 21:
            continue
        own = math.log(px.v[i0] / px.v[i0 - 1])
        hist = np.diff(np.log(px.v[i0 - 20:i0 + 1]))
        s20 = float(np.std(hist, ddof=1))
        entry_d, exit5_d = px.d[ie], px.d[ie + 5]
        if exit5_d >= C.HOLD:
            continue
        R1 = px.v[ie + 1] / px.v[ie] - 1; R5 = px.v[ie + 5] / px.v[ie] - 1
        dry = ry.change(d); ddx = dxy.change(d, log=True)
        # day after entry for the HAR variance forecast (forecast made at the entry close)
        h = hvar.get(px.d[ie + 1])
        rows.append(dict(date=d, types=sorted(ev[d]), cls=cls, dy2=dy2, r_spx=rs, d_ry=dry, d_dxy=ddx, own=own, s20=s20,
                         entry=entry_d, exit5=exit5_d, R1=R1, R5=R5, h=h))
    return rows


def sign_rule(rows, asset, rule, types=None):
    """Returns per-event (date, sign, R5) for traded events and the abstention count."""
    tr, ab = [], 0
    for e in rows:
        if types and not (set(e["types"]) & set(types)):
            continue
        if rule == "D1":
            s = PRIOR[asset].get(e["cls"], 0)
        else:  # D2 mechanism
            if asset == "gold":
                a = None if e["d_ry"] is None else -np.sign(e["d_ry"]); b = None if e["d_dxy"] is None else -np.sign(e["d_dxy"])
            else:
                a = None if e["r_spx"] is None else np.sign(e["r_spx"]); b = None if e["d_dxy"] is None else -np.sign(e["d_dxy"])
            s = int(a) if a is not None and b is not None and a == b and a != 0 else 0
        if s == 0:
            ab += 1
            continue
        tr.append((e["date"], s, e["R5"], e["R1"]))
    return tr, ab


def score_rule(tr, ab, asset):
    if len(tr) < 10:
        return dict(status="too few events", n=len(tr))
    net = np.array([s * r5 - C.COST for _, s, r5, _ in tr])
    p, mean, ci = C.block_boot_p(net, 10)
    cut = HALVES[asset][0]
    h1 = [x for (d, *_), x in zip(tr, net) if d < cut]; h2 = [x for (d, *_), x in zip(tr, net) if d >= cut]
    hit = float(np.mean([s * r5 > 0 for _, s, r5, _ in tr])); drift = float(np.mean([r5 > 0 for _, _, r5, _ in tr]))
    net1 = float(np.mean([s * r1 - C.COST for _, s, _, r1 in tr]))
    return dict(status="run", n=len(tr), abstained=ab, mean_net_5s=mean, ci90=ci, p=p,
                half1_mean=float(np.mean(h1)) if h1 else None, half2_mean=float(np.mean(h2)) if h2 else None,
                n_half1=len(h1), n_half2=len(h2), hit=hit, drift_up_share=drift, mean_net_1s=net1,
                gate_parts=dict(halves_positive=bool(h1 and h2 and np.mean(h1) > 0 and np.mean(h2) > 0), hit_above_drift=hit > drift))


def d3(rows, asset):
    split = HALVES[asset][0]
    def feats(e, mu=None, sd=None):
        own = e["own"] / e["s20"] if e["s20"] > 0 else 0.0
        dummies = [1.0 if e["cls"] == c else 0.0 for c in ("growth", "dovish", "riskoff")]
        drv = [e["d_ry"], e["d_dxy"]] if asset == "gold" else [e["r_spx"], e["d_dxy"]]
        return own, dummies, drv
    ok = [e for e in rows if all(v is not None for v in feats(e)[2])]
    tr = [e for e in ok if e["date"] < split and e["exit5"] < split]
    te = [e for e in ok if e["date"] >= split]
    if len(tr) < 30 or len(te) < 20:
        return dict(status="too few events", n_train=len(tr), n_test=len(te))
    F = lambda es: (np.array([[feats(e)[0]] for e in es]), np.array([feats(e)[1] for e in es]), np.array([feats(e)[2] for e in es], float))
    o_tr, c_tr, v_tr = F(tr); o_te, c_te, v_te = F(te)
    y_tr = np.array([e["R5"] > 0 for e in tr], float); y_te = np.array([e["R5"] > 0 for e in te], float)
    mo, so = o_tr.mean(0), o_tr.std(0) + 1e-12; mv, sv = v_tr.mean(0), v_tr.std(0) + 1e-12
    A_tr, A_te = (o_tr - mo) / so, (o_te - mo) / so
    B_tr = np.c_[A_tr, c_tr, (v_tr - mv) / sv]; B_te = np.c_[A_te, c_te, (v_te - mv) / sv]
    pa = C.logistic_predict(C.logistic_fit(A_tr, y_tr), A_te)
    pb = C.logistic_predict(C.logistic_fit(B_tr, y_tr), B_te)
    base = y_tr.mean()
    ba, bb, b0 = (pa - y_te) ** 2, (pb - y_te) ** 2, (base - y_te) ** 2
    p, gain, ci = C.block_boot_p(ba - bb, 10)
    return dict(status="run", n_train=len(tr), n_test=len(te), brier_own=float(ba.mean()), brier_cross=float(bb.mean()),
                brier_base_rate=float(b0.mean()), gain_vs_own=gain, ci90=ci, p=p, beats_base_rate=bool(bb.mean() < b0.mean()),
                hit_cross=float(np.mean((pb > 0.5) == (y_te > 0.5))))


def magnitude(rows, asset, model, preds=None):
    """preds: optional dict filled with {event date: (z_model, z_baseline)} for every event that has a prediction."""
    s0 = HALVES[asset][0]
    errs_b, errs_m, n_skip = [], [], 0
    usable = [e for e in rows if e["h"] is not None]
    for j, e in enumerate(usable):
        prior = [x for x in usable[:j] if x["exit5"] <= e["entry"]]
        if len(prior) < 15:
            n_skip += 1; continue
        z = lambda x: abs(x["R5"]) / math.sqrt(5 * x["h"])
        zb = float(np.mean([z(x) for x in prior]))
        if model == "M1":
            same = [z(x) for x in prior if x["cls"] == e["cls"]]
            zm = float(np.mean(same)) if len(same) >= 15 else zb
        else:
            pr = [x for x in prior if x["dy2"] is not None]
            if len(pr) >= 30 and e["dy2"] is not None:
                X = np.array([[1, abs(x["own"]) / x["s20"], abs(x["dy2"])] for x in pr]); yv = np.array([z(x) for x in pr])
                b = np.linalg.lstsq(X, yv, rcond=None)[0]
                zm = float(np.array([1, abs(e["own"]) / e["s20"], abs(e["dy2"])]) @ b)
            else:
                zm = zb
        if preds is not None:
            preds[e["date"]] = (zm, zb)
        if e["date"] < s0:
            continue
        s5 = math.sqrt(5 * e["h"]); a = abs(e["R5"])
        errs_b.append(abs(zb * s5 - a)); errs_m.append(abs(zm * s5 - a))
    if len(errs_b) < 20:
        return dict(status="too few events", n=len(errs_b))
    d = np.array(errs_b) - np.array(errs_m)
    p, gain, ci = C.block_boot_p(d, 10)
    return dict(status="run", n=len(errs_b), mae_vol_only=float(np.mean(errs_b)), mae_model=float(np.mean(errs_m)),
                gain=gain, ci90=ci, p=p)


def main():
    missing = [n for n in NEED if not C.have(n)]
    if missing:
        print("pending data ingestion:", missing)
        os.makedirs(OUT, exist_ok=True)
        json.dump(dict(status="pending data ingestion", missing=missing), open(os.path.join(OUT, "shock.json"), "w"), indent=1)
        return
    ev = {a: build_events(a) for a in ("gold", "btc")}
    D_res, M_res = {}, {}
    for a in ("gold", "btc"):
        for rule in ("D1", "D2"):
            D_res[f"{rule} {a}"] = score_rule(*sign_rule(ev[a], a, rule), a)
        D_res[f"D3 {a}"] = d3(ev[a], a)
        for m in ("M1", "M2"):
            M_res[f"{m} {a}"] = magnitude(ev[a], a, m)
    for t in ("FOMC", "CPI", "NFP"):
        D_res[f"D4 gold {t}"] = score_rule(*sign_rule(ev["gold"], "gold", "D1", [t]), "gold")
    for fam in (D_res, M_res):
        adj = C.holm({k: v.get("p", float("nan")) for k, v in fam.items()})
        for k, v in fam.items():
            v["p_holm"] = adj[k]
            if v["status"] != "run":
                v["pass"] = False
            elif k.startswith(("D1", "D2", "D4")):
                v["pass"] = bool(adj[k] < 0.05 and v["mean_net_5s"] > 0 and v["gate_parts"]["halves_positive"] and v["gate_parts"]["hit_above_drift"])
            elif k.startswith("D3"):
                v["pass"] = bool(adj[k] < 0.05 and v["beats_base_rate"])
            else:
                v["pass"] = bool(adj[k] < 0.05)
    counts = {a: {c: sum(e["cls"] == c for e in ev[a]) for c in ("hawkish", "growth", "dovish", "riskoff", "unclassified")} for a in ev}
    out = dict(prereg="research/v2/PHASE1_PREREG.md (V2-P1) sections 1-3, 6", events=counts,
               n_events={a: len(ev[a]) for a in ev}, direction=D_res, magnitude=M_res)
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, "shock.json"), "w"), indent=1, default=str)
    print("events:", out["n_events"], counts)
    for k, v in {**D_res, **M_res}.items():
        print(k, {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk not in ("ci90", "gate_parts")})


if __name__ == "__main__":
    main()
