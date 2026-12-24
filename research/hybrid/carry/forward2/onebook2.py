#!/usr/bin/env python3
"""FWD-ONEBOOK2: the one-book Bitcoin comparison restarted with the weight fault repaired (FWD_ONEBOOK2_PREREG.md). Paper only.

  python3 research/hybrid/carry/forward2/onebook2.py launch     # once, before the first decision
  python3 research/hybrid/carry/forward2/onebook2.py run        # daily, after FWD-HYB's run
  python3 research/hybrid/carry/forward2/onebook2.py evaluate   # descriptive before 2027-12-24
  python3 research/hybrid/carry/forward2/onebook2.py selftest   # made-up data only

Books, prices, costs and statistics are FWD-CARRY's own unchanged code; only the reading of the Hybrid weight, the start
date and the folders differ.
"""
import csv, datetime as dt, hashlib, io, json, os, sys
from contextlib import redirect_stdout
HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(HERE, "..", "forward")
sys.path.insert(0, OLD)
import carry_fwd as C  # noqa: E402

C.DATA, C.LOG = os.path.join(HERE, "data"), os.path.join(HERE, "log")
FIRST, VERDICT = "2026-12-25", "2027-12-24"
BOOKS = ("ONEBOOK", "HYBK")
LAUNCH = os.path.join(HERE, "launch.json")
DEC = os.path.join(C.LOG, "decisions.csv")


def rules_hash():
    h = hashlib.sha256()
    for p in (os.path.abspath(__file__), os.path.join(HERE, "FWD_ONEBOOK2_PREREG.md"), os.path.join(OLD, "carry_fwd.py")):
        with open(p, "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:16]


def weights(journal, logged, first, last):
    """{day: (weight, source)}: logged days keep theirs, other days take the newest journal row dated that day or earlier."""
    out, day = {}, first
    while day <= last:
        d = day.isoformat()
        if d in logged:
            out[d] = (float(logged[d]["w_hybf"]), logged[d]["w_source"])
        else:
            have = [k for k in journal if k <= d]
            if not have:
                raise SystemExit("FAILED: Hybrid's journal has no Bitcoin row to use")
            k = max(have)
            out[d] = (journal[k], "journal" if k == d else f"older row {k}")
        day += dt.timedelta(days=1)
    return out


def keep(row, extra=()):
    return {k: v for k, v in row.items() if k in ("date", "X", "P", "fhat_ann", "w_hybf", "w_source", *extra) or k.startswith(BOOKS)}


def cmd_launch():
    if os.path.exists(LAUNCH):
        print("already launched"); return
    now = dt.datetime.now(C.UTC)
    assert now.date().isoformat() < FIRST, "launch must come before the first decision"
    info = dict(launched=now.isoformat(timespec="seconds"), rules_hash=rules_hash(), first_decision=FIRST, verdict=VERDICT)
    json.dump(info, open(LAUNCH, "w"), indent=1)
    print(info)


def cmd_run():
    now = dt.datetime.now(C.UTC)
    L, rh = json.load(open(LAUNCH)), rules_hash()
    if rh != L["rules_hash"]:
        print(f"RULES CHANGED: {rh} != {L['rules_hash']}. FWD-ONEBOOK2 halted."); sys.exit(2)
    C.fetch(now)
    first = dt.date.fromisoformat(FIRST)
    if now.date() < first:
        print("before the first decision: prices saved only"); return
    journal = C.hybf_weights()
    if not journal:
        print("FAILED: Hybrid's journal could not be read, nothing logged"); sys.exit(1)
    logged = {r["date"]: r for r in csv.DictReader(open(DEC))} if os.path.exists(DEC) else {}
    W = weights(journal, logged, first, now.date())
    dec, daily = C.simulate(C.load_store(), {d: w for d, (w, _) in W.items()}, first, now.date())
    new = []
    for r in dec:
        if r["date"] not in logged:
            r["w_source"] = W[r["date"]][1]
            new.append(dict(keep(r), backfilled=int(r["date"] < now.date().isoformat()), run_at=now.isoformat(timespec="seconds"), rules_hash=rh))
    mism = [r["date"] for r in dec if r["date"] in logged and any(
        abs(float(r[f"{k}_{q}_qty"]) - float(logged[r["date"]][f"{k}_{q}_qty"])) > 1e-6 for k in BOOKS for q in ("spot", "perp"))]
    os.makedirs(C.LOG, exist_ok=True)
    if new:
        head = not os.path.exists(DEC)
        with open(DEC, "a", newline="") as f:
            w = csv.DictWriter(f, list(new[0]))
            if head:
                w.writeheader()
            w.writerows(new)
    if daily:
        rows = [keep(r) for r in daily]
        with open(os.path.join(C.LOG, "daily.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(f"logged {len(new)} decisions, {len(daily)} return days; replay mismatches: {mism or 'none'}")
    for r in new:
        print(" ", r["date"], "hybrid weight", r["w_hybf"], f"({r['w_source']})", {k: (r[f"{k}_spot_qty"], r[f"{k}_perp_qty"]) for k in BOOKS})
    if not any(r["date"] == now.date().isoformat() for r in dec):
        print("FAILED: no decision for today, the 00:00 price is missing"); sys.exit(1)
    if W[now.date().isoformat()][1] != "journal":
        print("NOTE: Hybrid has no Bitcoin row for today yet")


def cmd_evaluate():
    import numpy as np
    rows = list(csv.DictReader(open(os.path.join(C.LOG, "daily.csv"))))
    R = {k: np.array([float(r[f"{k}_ret"]) for r in rows]) for k in BOOKS}

    def stats(x):
        eq = np.cumprod(1 + x)
        return dict(total_pct=round((eq[-1] - 1) * 100, 2), sharpe=round(x.mean() / x.std() * 365 ** .5, 2) if x.std() else None,
                    maxdd_pct=round(float((eq / np.maximum.accumulate(np.r_[1, eq])[1:] - 1).min()) * 100, 2))
    b = C.RULES["boot"]
    v = C.boot(R["ONEBOOK"] - R["HYBK"], b["seed"], b["reps"], b["block"])
    m, liq = {k: stats(x) for k, x in R.items()}, int(rows[-1]["ONEBOOK_liq_flag"])
    v["other_conditions_met"] = bool(v["ci90_pct"][0] > 0 and (m["ONEBOOK"]["sharpe"] or 0) > (m["HYBK"]["sharpe"] or 0)
                                     and m["ONEBOOK"]["maxdd_pct"] >= m["HYBK"]["maxdd_pct"] - 2 and liq == 0)
    dec = list(csv.DictReader(open(DEC)))
    final = len(rows) >= 364
    print(json.dumps(dict(days=len(rows), final=final, books=m, liquidation_flags=liq, V2=v,
                          older_weight_days=[r["date"] for r in dec if r["w_source"] != "journal"],
                          rows_filled_in_later=[r["date"] for r in dec if r["backfilled"] == "1"],
                          note="compare p with Holm over V1 and V2" if final else f"DESCRIPTIVE ONLY: verdict {VERDICT}"), indent=1))


def cmd_selftest():
    J = {"2001-01-01": 0.2, "2001-01-03": 0.5}
    w = weights(J, {"2001-01-02": dict(w_hybf="0.9", w_source="journal")}, dt.date(2001, 1, 1), dt.date(2001, 1, 4))
    assert w == {"2001-01-01": (0.2, "journal"), "2001-01-02": (0.9, "journal"), "2001-01-03": (0.5, "journal"), "2001-01-04": (0.5, "older row 2001-01-03")}, w
    with redirect_stdout(io.StringIO()):
        C.cmd_selftest()
    print("selftest ok")


if __name__ == "__main__":
    dict(launch=cmd_launch, run=cmd_run, evaluate=cmd_evaluate, selftest=cmd_selftest)[sys.argv[1] if len(sys.argv) > 1 else "run"]()
