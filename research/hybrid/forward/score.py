#!/usr/bin/env python3
"""Scoring for FWD-HYB with the funding its rules promise (repair approved by AP, 24 Dec 2026; see REPAIRS.md).

  python3 research/hybrid/forward/score.py        # use this in place of `fwd_hybrid.py evaluate`

FWD_HYB_PREREG.md section 4 charges Kraken's real funding and the assumed rate only when a day is missing.
`fwd_hybrid.py evaluate` never fetched that funding, so it always used the assumed 8% (Bitcoin) and 5% (gold) a year.
This program fetches it, keeps it in data/ (Kraken shows about one year only) and then calls the unchanged `evaluate`.
It touches scoring alone: no decision, position, row, verdict rule or fingerprinted file changes, and the daily run never
sees this funding, because the frozen models were fitted without it.
"""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fwd_hybrid as FH  # noqa: E402
import pit, sim  # noqa: E402

DATA = os.path.join(HERE, "data")
SYMS = {"btc": "PF_XBTUSD", "gold": "PF_PAXGUSD"}
FIRST = "2026-12-01"


def keep_funding(asset, sym):
    """Add new hourly rates to the stored file, never change an old one, and return them all."""
    p = os.path.join(DATA, f"funding_{asset}.csv")
    old = {r["t"]: r["rate"] for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
    for x in json.loads(pit.get(f"https://futures.kraken.com/derivatives/api/v4/historicalfundingrates?symbol={sym}"))["rates"]:
        if x["timestamp"] >= FIRST:
            old.setdefault(x["timestamp"][:19] + "Z", repr(float(x["relativeFundingRate"])))
    os.makedirs(DATA, exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t", "rate"])
        w.writerows(sorted(old.items()))
    return old


def main():
    rates = {a: keep_funding(a, s) for a, s in SYMS.items()}
    fresh = FH.SH.fresh_store

    def store_with_funding():
        d = fresh()
        for a, v in rates.items():
            pit.save(sim.ASSETS[a]["funding"], ["relative_funding_rate"],
                     [dict(t=t, available_at=t, relative_funding_rate=r) for t, r in v.items()], dict(source="Kraken Futures historicalfundingrates"))
        pit.save(sim.ASSETS["btc"]["funding_proxy"], ["funding_rate_8h"], [], dict(source="empty: only needed before Kraken's history"))
        return d
    FH.SH.fresh_store = store_with_funding
    charged = {}
    build = FH.SH.build

    def build_and_note(asset, end):
        D = build(asset, end)
        first = FH.launch_info()["first_decision"]
        days = [i for i, d in enumerate(D.days) if d.isoformat() >= first and d < end]
        assumed = D.cfg["funding_assumed"] / 365.0
        charged[asset] = dict(days=len(days), real_rate_days=int(sum(abs(D.funding_daily[i] - assumed) > 1e-12 for i in days)),
                              mean_pct_a_year=round(float(100 * 365 * sum(D.funding_daily[i] for i in days) / max(len(days), 1)), 2))
        return D
    FH.SH.build = build_and_note
    FH.cmd_evaluate()
    p = os.path.join(FH.OUT, "evaluation.json")
    out = json.load(open(p))
    rows = list(csv.DictReader(open(FH.LOG)))
    out["funding_charged"] = charged
    out["rows_filled_in_later"] = sorted({f"{r['date']} {r['asset']}" for r in rows if r["backfilled"] == "1"})
    json.dump(out, open(p, "w"), indent=1)
    print("funding charged:", charged)
    print("rows filled in later:", out["rows_filled_in_later"] or "none")


if __name__ == "__main__":
    main()
