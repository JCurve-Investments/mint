"""Score the reader against the frozen hand labels and compare with current MINT (READER_PREREG sections 1 and 5).

Usage: python score.py [replay_file]   (default data/reader_outputs_claude.jsonl)
Writes results.json and misses.csv next to this file.
"""
import csv
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reader  # noqa: E402

LABELS_SHA = "b298696a01d43d9a16498d2a84d8ebc2e00dab4a3a6daf1305fe7a7f153d1153"
MINT_CHANNEL = {"B1": "adoption_access", "B2": "security_trust", "B4": "investment_flows", "G1": "usd",
                "G2": "rates_liquidity", "G3": "rates_liquidity", "G4": "official_demand", "G5": "investment_flows"}
MINT_TYPE = {"B1": "regulation_legal", "B2": "security_failure", "B4": "fund_flows", "G5": "fund_flows",
             "G2": "monetary_policy", "G3": "macro_data", "G4": "official_gold"}  # G1: no equivalent -> wrong


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(c - h, 4), round(c + h, 4)


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value; b = reader right & MINT wrong, c = reader wrong & MINT right."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def load_labels(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == LABELS_SHA, "labels changed after freeze"
    return {r["id"]: r for r in csv.DictReader(raw.decode().splitlines())}


def main(replay_path):
    labels = load_labels(HERE / "labels.csv")
    inputs = {d["id"]: reader.ReaderInput(**d) for d in map(json.loads, open(HERE / "data/reader_inputs.jsonl"))}
    replay = reader.load_replay(Path(replay_path))
    base = json.loads((HERE / "data/mint_baseline.json").read_text())
    ids = list(inputs)
    recs = {i: reader.read(inputs[i], "replay", replay) for i in ids}

    def acc(pred_ok):
        k = sum(pred_ok.values())
        return {"correct": k, "n": len(pred_ok), "acc": round(k / len(pred_ok), 4), "wilson95": wilson(k, len(pred_ok))}

    R, M = {}, {}
    R["event_type"] = {i: recs[i].event_type == labels[i]["event_type"] for i in ids}
    R["novelty"] = {i: recs[i].novelty == labels[i]["novelty"] for i in ids}
    R["channel"] = {i: recs[i].channel == labels[i]["channel"] for i in ids}
    signed = [i for i in ids if labels[i]["sign"] != "0"]
    R["sign"] = {i: recs[i].sign == int(labels[i]["sign"]) for i in signed}
    R["mechanism"] = {i: R["channel"][i] and recs[i].sign == int(labels[i]["sign"]) for i in ids}
    nonevent = [i for i in ids if labels[i]["event_type"] in reader.NON_EVENTS]
    R["nonevent_recall"] = {i: recs[i].event_type in reader.NON_EVENTS for i in nonevent}

    for i in ids:
        f = base[i]["factor"]
        msign = {"up": 1, "down": -1}.get(base[i]["prediction"], 0)
        M.setdefault("event_type", {})[i] = MINT_TYPE.get(f) == labels[i]["event_type"]
        M.setdefault("novelty", {})[i] = ("new" if base[i]["is_new_event"] else "repeat") == labels[i]["novelty"]
        M.setdefault("channel", {})[i] = MINT_CHANNEL[f] == labels[i]["channel"]
        if i in signed:
            M.setdefault("sign", {})[i] = msign == int(labels[i]["sign"])
        M.setdefault("mechanism", {})[i] = MINT_CHANNEL[f] == labels[i]["channel"] and msign == int(labels[i]["sign"])
    M["nonevent_recall"] = {i: False for i in nonevent}  # MINT treats every stored headline as an event

    order = ["channel", "sign", "mechanism", "event_type", "novelty", "nonevent_recall"]
    comp, ps = {}, []
    for m in order:
        b = sum(1 for i in R[m] if R[m][i] and not M[m][i])
        c = sum(1 for i in R[m] if not R[m][i] and M[m][i])
        p = mcnemar_exact(b, c)
        ps.append(p)
        comp[m] = {"reader": acc(R[m]), "mint": acc(M[m]), "reader_only_right": b, "mint_only_right": c, "p": p}
    for m, a in zip(order, holm(ps)):
        comp[m]["p_holm"] = round(a, 6)

    # mechanism on real channels only (hand channel != none), reported for fairness to MINT
    real = [i for i in ids if labels[i]["channel"] != "none"]
    comp["mechanism_real_channel_only"] = {"reader": acc({i: R["mechanism"][i] for i in real}),
                                           "mint": acc({i: M["mechanism"][i] for i in real})}

    gate = {"event_type": acc(R["event_type"]), "novelty": acc(R["novelty"])}
    gate["pass"] = gate["event_type"]["acc"] >= 0.90 and gate["novelty"]["acc"] >= 0.90
    per_asset = {a: {m: acc({i: R[m][i] for i in ids if inputs[i].asset == a}) for m in ("event_type", "novelty")}
                 for a in ("Gold", "Bitcoin")}
    secondary = {
        "scheduled": acc({i: recs[i].scheduled == (labels[i]["scheduled"] == "true") for i in ids}),
        "surprise": acc({i: recs[i].surprise == labels[i]["surprise"] for i in ids}),
        "invalid_answers": sum(1 for i in ids if not recs[i].valid),
    }
    conf = Counter((labels[i]["event_type"], recs[i].event_type) for i in ids if not R["event_type"][i])
    nov = Counter((labels[i]["novelty"], recs[i].novelty) for i in ids if not R["novelty"][i])
    out = {"replay": str(replay_path), "prompt_sha256": reader.prompt_sha256(), "gate": gate, "per_asset": per_asset,
           "secondary": secondary, "comparison_vs_mint": comp,
           "event_type_confusions": [[a, b, n] for (a, b), n in conf.most_common()],
           "novelty_confusions": [[a, b, n] for (a, b), n in nov.most_common()]}
    (HERE / "results.json").write_text(json.dumps(out, indent=1))
    with open(HERE / "misses.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "asset", "headline", "field", "hand", "reader", "mint_factor", "reader_rationale"])
        for i in ids:
            for fld in ("event_type", "novelty", "channel", "sign"):
                hv = labels[i][fld]
                rv = getattr(recs[i], fld)
                if str(rv) != hv:
                    w.writerow([i, inputs[i].asset, inputs[i].headline, fld, hv, rv, base[i]["factor"], recs[i].rationale])
    print(json.dumps({"gate": gate, "per_asset": per_asset, "secondary": secondary}, indent=1))
    print(json.dumps(comp, indent=1))
    print(conf.most_common(15)); print(nov.most_common())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "data/reader_outputs_claude.jsonl")
