"""Score V2-R2 (R2_PREREG sections 2-4).

Gate (interim until 200 fresh headlines): event type and novelty accuracy of the reader against the frozen auditor
consensus (r2/data/auditor_labels.csv). PR-1: reader calls (fixed rule) vs MINT's stored calls, 4/24/72 h outcomes from
MINT's own hourly prices, paper trades with 0.18% round-trip cost.

Usage: python3 r2/score_r2.py [--ref origin/main]   (run from the repository root or anywhere inside it)
"""
import argparse, csv, hashlib, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parents[2]
sys.path.insert(0, str(REPO / "research" / "intel"))
sys.path.insert(0, str(ROOT))
import audit  # noqa: E402
from score import wilson, mcnemar_exact, holm  # noqa: E402

LABELS_SHA = "246b2a8f79d423f9ba191877f826b827c20c5b44fb2bc84dcae59d3d2c5c3267"
SNAP = ROOT / "data" / "seen_events_5c33b9d16.json"
COST = 0.18
HORIZONS = (4, 24, 72)
GAP_H = 6
NO_CALL_TYPES = {"price_report", "opinion_forecast", "other"}
B = 5000


def jl(path):
    return {(r := json.loads(l))["id"]: r for l in open(path, encoding="utf-8") if l.strip()}


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def episodes(events):
    """Episode id per event: same-asset events less than GAP_H hours apart share an episode."""
    out, last = {}, {}
    k = 0
    for e in sorted(events, key=lambda e: e["t0"]):
        a = e["asset"]
        if a in last and e["t0"] - last[a][0] < GAP_H * 3600:
            out[e["id"]] = last[a][1]
        else:
            k += 1; out[e["id"]] = k
        last[a] = (e["t0"], out[e["id"]])
    return out


def boot_mean(vals, eps, seed=1):
    """Episode-block bootstrap 95% CI of the mean of vals (list aligned with eps)."""
    if not vals:
        return None, None, None
    groups = defaultdict(list)
    for v, g in zip(vals, eps):
        groups[g].append(v)
    keys = list(groups); rng = random.Random(seed); means = []
    for _ in range(B):
        s = [v for k in (rng.choice(keys) for _ in keys) for v in groups[k]]
        means.append(sum(s) / len(s))
    means.sort()
    m = sum(vals) / len(vals)
    p = sum(x <= 0 for x in means) / B          # one-sided share at or below 0
    return m, (means[int(0.025 * B)], means[int(0.975 * B)]), min(1.0, 2 * min(p, 1 - p))


def mann_whitney_p(x, y):
    from scipy.stats import mannwhitneyu
    return float(mannwhitneyu(x, y, alternative="two-sided").pvalue) if x and y else None


def gate(reader_out):
    lab = list(csv.DictReader(open(HERE / "data" / "auditor_labels.csv")))
    assert hashlib.sha256((HERE / "data" / "auditor_labels.csv").read_bytes()).hexdigest() == LABELS_SHA
    A1, A2 = jl(HERE / "data/auditors/A1.jsonl"), jl(HERE / "data/auditors/A2.jsonl")
    sh = HERE / "shadow" / "auditor_labels.csv"
    if sh.exists():                       # forward headlines, in time order, until the fresh set reaches 200
        fwd = sorted(csv.DictReader(open(sh)), key=lambda r: reader_out[r["id"]].get("detected", r["id"]))
        lab += fwd[:max(0, 200 - len(lab))]
        A1.update(jl(HERE / "shadow/auditor_A1.jsonl")); A2.update(jl(HERE / "shadow/auditor_A2.jsonl"))
    res = {"n": len(lab), "status": "interim" if len(lab) < 200 else "final"}
    misses = []
    for f in ("event_type", "novelty", "channel", "sign"):
        rows = [r for r in lab if r[f] != ""]
        ok = [str(reader_out[r["id"]].get(f)) == r[f] for r in rows]
        k = sum(ok)
        res[f] = {"n": len(rows), "correct": k, "acc": k / len(rows), "wilson95": wilson(k, len(rows)),
                  "auditor_agreement": sum(str(A1[r["id"]].get(f)) == str(A2[r["id"]].get(f)) for r in lab) / len(lab),
                  "auditor_kappa": kappa([str(A1[r["id"]].get(f)) for r in lab], [str(A2[r["id"]].get(f)) for r in lab])}
        misses += [{"id": r["id"], "field": f, "truth": r[f], "reader": reader_out[r["id"]].get(f),
                    "rationale": reader_out[r["id"]].get("rationale", "")} for r, o in zip(rows, ok) if not o]
    mech = [r for r in lab if r["channel"] != "" and r["sign"] != ""]
    res["mechanism"] = {"n": len(mech), "acc": sum(reader_out[r["id"]]["channel"] == r["channel"]
                                                   and str(reader_out[r["id"]]["sign"]) == r["sign"] for r in mech) / len(mech)}
    res["gate_pass_if_final"] = res["event_type"]["acc"] >= 0.9 and res["novelty"]["acc"] >= 0.9
    return res, misses


def pr1(reader_out, ref):
    seen = json.loads(SNAP.read_text())
    if (HERE / "shadow" / "reader_outputs.jsonl").exists():     # forward events come from MINT's live file
        live = json.loads(audit.git("show", f"{ref}:data/seen_events.json"))
        have = {e["id"] for e in seen["events"]}
        seen["events"] += [e for e in live["events"] if e["id"] not in have]
    ser = {a: audit.Series(audit.load_prices(ref, a.lower())[0]) for a in ("Bitcoin", "Gold")}
    vol = {}
    ev = []
    for e in seen["events"]:
        if e["factor"] == "market" or e["id"] not in reader_out:
            continue
        r = reader_out[e["id"]]
        t0 = audit.ts(e["first_seen"]); s = ser[e["asset"]]
        rets = {h: s.ret(t0, t0 + h * 3600) for h in HORIZONS}
        if rets[24] is None:
            continue
        # trailing 30-day hourly volatility (std of hourly log returns, %), for P4 only
        hr = [s.ret(t0 - (i + 1) * 3600, t0 - i * 3600) for i in range(720)]
        hr = [x for x in hr if x is not None]
        sd = (sum((x - sum(hr) / len(hr)) ** 2 for x in hr) / (len(hr) - 1)) ** 0.5 if len(hr) > 48 else None
        q = (r["novelty"] == "new" and r["event_type"] not in NO_CALL_TYPES and int(r["sign"]) != 0)
        md = (e.get("prediction") or {}).get("direction")
        ad = (e.get("analysis") or {}).get("direction")
        ev.append({"id": e["id"], "asset": e["asset"], "t0": t0, "rets": rets, "q": q,
                   "reader": int(r["sign"]) if q else 0,
                   "mint": {"up": 1, "down": -1}.get(md, 0), "mint_first": {"up": 1, "down": -1}.get(ad, 0),
                   "absz": abs(rets[24]) / (sd * math.sqrt(24)) if sd else None})
    eps = episodes(ev)
    out = {"n_events_with_24h": len(ev), "n_episodes": len(set(eps.values())),
           "n_Q": sum(e["q"] for e in ev), "n_Q_episodes": len({eps[e["id"]] for e in ev if e["q"]}),
           "by_asset_Q": dict(Counter(e["asset"] for e in ev if e["q"])), "horizons": {}}
    for h in HORIZONS:
        Q = [e for e in ev if e["q"] and e["rets"][h] is not None and e["rets"][h] != 0]
        hit = [1.0 if e["reader"] * e["rets"][h] > 0 else 0.0 for e in Q]
        mint_on_q = [e for e in Q if e["mint"] != 0]
        hq = {"n": len(Q)}
        if Q:
            m, ci, p = boot_mean([x - 0.5 for x in hit], [eps[e["id"]] for e in Q])
            hq["P1_reader_hit"] = {"rate": sum(hit) / len(hit), "ci95": [0.5 + ci[0], 0.5 + ci[1]], "p": p}
            rh = [e["reader"] * e["rets"][h] > 0 for e in mint_on_q]
            mh = [e["mint"] * e["rets"][h] > 0 for e in mint_on_q]
            b = sum(x and not y for x, y in zip(rh, mh)); c = sum(y and not x for x, y in zip(rh, mh))
            hq["P2_reader_vs_mint"] = {"n": len(mint_on_q), "reader_hit": sum(rh) / max(1, len(rh)),
                                       "mint_hit": sum(mh) / max(1, len(mh)), "reader_only": b, "mint_only": c,
                                       "p": mcnemar_exact(b, c)}
            net = [e["reader"] * e["rets"][h] - COST for e in Q]
            m, ci, p = boot_mean(net, [eps[e["id"]] for e in Q])
            hq["P3_reader_net_trade"] = {"mean_pct": m, "ci95": ci, "p": p, "sum_pct": sum(net)}
            diff = [(e["reader"] - e["mint"]) * e["rets"][h] for e in mint_on_q]
            m2, ci2, p2 = boot_mean(diff, [eps[e["id"]] for e in mint_on_q])
            hq["P3_paired_vs_mint"] = {"mean_diff_pct": m2, "ci95": ci2, "p": p2}
            hq["always_up_on_Q"] = sum(e["rets"][h] > 0 for e in Q) / len(Q)
            hq["always_down_on_Q"] = sum(e["rets"][h] < 0 for e in Q) / len(Q)
        allm = [e for e in ev if e["mint"] != 0 and e["rets"][h] not in (None, 0)]
        mnet = [e["mint"] * e["rets"][h] - COST for e in allm]
        mm, mci, _ = boot_mean(mnet, [eps[e["id"]] for e in allm])
        hq["mint_all_calls"] = {"n": len(allm), "hit": sum(e["mint"] * e["rets"][h] > 0 for e in allm) / max(1, len(allm)),
                                "mean_net_pct": mm, "ci95": mci}
        af = [e for e in ev if e["mint_first"] != 0 and e["rets"][h] not in (None, 0)]
        hq["mint_first_analysis_calls"] = {"n": len(af), "hit": sum(e["mint_first"] * e["rets"][h] > 0 for e in af) / max(1, len(af))}
        out["horizons"][f"{h}h"] = hq
    h24 = out["horizons"]["24h"]
    if "P1_reader_hit" in h24:
        ps = [h24["P1_reader_hit"]["p"], h24["P2_reader_vs_mint"]["p"], h24["P3_reader_net_trade"]["p"]]
        adj = holm(ps)
        out["holm_24h"] = {"P1": adj[0], "P2": adj[1], "P3": adj[2]}
        out["success"] = (h24["P2_reader_vs_mint"]["reader_hit"] > h24["P2_reader_vs_mint"]["mint_hit"] and adj[1] < 0.05
                          and h24["P3_reader_net_trade"]["ci95"][0] > 0)
    qz = [e["absz"] for e in ev if e["q"] and e["absz"] is not None]
    nz = [e["absz"] for e in ev if not e["q"] and e["absz"] is not None]
    out["P4_abs_move_z"] = {"Q_median": sorted(qz)[len(qz) // 2] if qz else None,
                            "nonQ_median": sorted(nz)[len(nz) // 2] if nz else None, "p": mann_whitney_p(qz, nz)}
    return out, ev


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ref", default="origin/main"); a = ap.parse_args()
    reader_out = jl(HERE / "data" / "reader_outputs.jsonl")
    sh = HERE / "shadow" / "reader_outputs.jsonl"
    if sh.exists():
        fwd = jl(sh); inp = {}
        for p in (HERE / "shadow" / "work").glob("*/inputs.jsonl"):
            inp.update(jl(p))
        for i, r in fwd.items():
            r.setdefault("detected", inp.get(i, {}).get("detected", ""))
        reader_out.update(fwd)
    g, misses = gate(reader_out)
    p, ev = pr1(reader_out, a.ref)
    res = {"gate": g, "PR1": p}
    (HERE / "results_r2.json").write_text(json.dumps(res, indent=1, default=str))
    with open(HERE / "misses_r2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "field", "truth", "reader", "rationale"]); w.writeheader(); w.writerows(misses)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
