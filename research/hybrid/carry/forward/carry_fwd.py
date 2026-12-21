#!/usr/bin/env python3
"""FWD-CARRY: forward paper shadows CARRY-2b and the one-book Bitcoin hybrid (FWD_CARRY_PREREG.md). Paper only.

  python3 research/hybrid/carry/forward/carry_fwd.py launch     # once, before the first decision: writes launch.json (rules hash)
  python3 research/hybrid/carry/forward/carry_fwd.py run        # daily: fetch public data, log decisions, rebuild the ledger
  python3 research/hybrid/carry/forward/carry_fwd.py evaluate   # verdict statistics (descriptive before 2027-12-21)
  python3 research/hybrid/carry/forward/carry_fwd.py selftest   # synthetic data only (never real dates)

No exchange account, no keys, no orders. Public Kraken Futures data, Yahoo ^IRX, FWD-HYB's HYBF journal (read only).
"""
import os, sys, csv, json, math, hashlib, subprocess, urllib.request, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
DATA = os.path.join(HERE, "data")
LOG = os.path.join(HERE, "log")
UTC = dt.timezone.utc

RULES = {
    "version": "FWD-CARRY-1",
    "first_decision": "2026-12-22",
    "verdict_date": "2027-12-21",
    "start_equity": 10000.0,
    "notional": 0.75,
    "resize_band": 0.10,
    "perp_band": 0.02,
    "taker": {"spot": 0.0045, "perp": 0.0009},
    "maker": {"spot": 0.0025, "perp": 0.0002},
    "b0k": {"enter_above": 0.05, "stay_above": 0.0, "window_days": 7},
    "c1": {"ewma_halflife_days": 7, "h_in_days": 60, "h_out_days": 30},
    "c3": {"haircut": 0.0025},
    "c4": "carry spot and perp legs fill one decision later at that decision's price, maker costs",
    "onebook": "spot qty from CARRY-2b's carry state (maker, 1-day fill); perp net = w_hybf*E/X - spot qty, taker, daily within 2% band",
    "hybk": "perp qty = w_hybf*E/X, taker, same 2% band (HYBF replica on the same Kraken prices and costs)",
    "funding": "Kraken PF_XBTUSD relativeFundingRate, hourly; holding over day D earns/pays hours stamped in (D 00:00, D+1 00:00]",
    "liquidation_flag": "net short notional S>0 and S*(high/X-1) >= collateral - 0.01*S*high/X, collateral = E - spot value",
    "hybf_source": "research/hybrid/forward/log/journal.csv on origin/claude/project-thread-evowtm, model HYBF, asset btc",
    "boot": {"block": 21, "reps": 2000, "seed": 20271221},
}
PFS = ("B0K", "C2B", "HYBK", "ONEBOOK")
KR = "https://futures.kraken.com"


def rules_hash():
    h = hashlib.sha256(json.dumps(RULES, sort_keys=True).encode())
    with open(os.path.join(HERE, "FWD_CARRY_PREREG.md"), "rb") as f:
        h.update(f.read())
    return h.hexdigest()[:16]


# ------------------------------------------------------------------ data (append-only stores)
def _get(url, ua=None):
    req = urllib.request.Request(url, headers={"User-Agent": ua} if ua else {})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def _merge(name, rows, key):
    path = os.path.join(DATA, name)
    old = {}
    if os.path.exists(path):
        for r in csv.DictReader(open(path)):
            old[r[key]] = r
    for r in rows:
        old.setdefault(r[key], r)          # never overwrite a stored value
    os.makedirs(DATA, exist_ok=True)
    keys = sorted(old)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(old[keys[0]]))
        w.writeheader()
        for k in keys:
            w.writerow(old[k])


def fetch(now):
    d = _get(f"{KR}/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD")
    _merge("funding_1h.csv", [dict(t=r["timestamp"], rel=r["relativeFundingRate"]) for r in d["rates"]
                              if r["timestamp"] >= "2025-12-01" and dt.datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")) <= now], "t")
    day0 = dt.datetime(now.year, now.month, now.day, tzinfo=UTC)
    frm, to = int((day0 - dt.timedelta(days=40)).timestamp()), int(day0.timestamp())
    for kind, name in (("spot", "index_1d.csv"), ("trade", "perp_1d.csv")):
        c = _get(f"{KR}/api/charts/v1/{kind}/PF_XBTUSD/1d?from={frm}&to={to}")["candles"]
        rows = []
        for x in c:
            t = dt.datetime.fromtimestamp(int(x["time"]) / 1000, UTC)
            if t + dt.timedelta(days=1) <= now:   # completed candles only
                rows.append(dict(day=t.date().isoformat(), open=x["open"], high=x["high"], low=x["low"], close=x["close"]))
        _merge(name, rows, "day")
    y = _get("https://query1.finance.yahoo.com/v8/finance/chart/%5EIRX?range=1mo&interval=1d", ua="Mozilla/5.0")["chart"]["result"][0]
    rows = []
    for t, c in zip(y["timestamp"], y["indicators"]["quote"][0]["close"]):
        day = dt.datetime.fromtimestamp(t, UTC).date()
        if c is not None and day < now.date():
            rows.append(dict(day=day.isoformat(), close=c))
    _merge("irx_1d.csv", rows, "day")


def hybf_weights():
    """HYBF btc positions by decision date from FWD-HYB's journal (read only)."""
    try:
        subprocess.run(["git", "-C", ROOT, "fetch", "-q", "origin", "claude/project-thread-evowtm"], check=True, timeout=900)
        txt = subprocess.run(["git", "-C", ROOT, "show", "FETCH_HEAD:research/hybrid/forward/log/journal.csv"],
                             check=True, capture_output=True, text=True).stdout
    except Exception as e:  # noqa: BLE001
        print("HYBF journal unavailable:", e)
        return {}
    return {r["date"]: float(r["position"]) for r in csv.DictReader(txt.splitlines()) if r["model"] == "HYBF" and r["asset"] == "btc"}


def load_store():
    def rd(n):
        p = os.path.join(DATA, n)
        return list(csv.DictReader(open(p))) if os.path.exists(p) else []
    fund = {}
    for r in rd("funding_1h.csv"):
        t = dt.datetime.fromisoformat(r["t"].replace("Z", "+00:00"))
        day = (t - dt.timedelta(seconds=1)).date()       # hour stamped t belongs to the day containing (t-1h, t]
        fund.setdefault(day, []).append(float(r["rel"]))
    idx = {dt.date.fromisoformat(r["day"]): (float(r["close"]), float(r["high"])) for r in rd("index_1d.csv")}
    perp = {dt.date.fromisoformat(r["day"]): float(r["close"]) for r in rd("perp_1d.csv")}
    irx = sorted((dt.date.fromisoformat(r["day"]), float(r["close"])) for r in rd("irx_1d.csv"))
    return fund, idx, perp, irx


# ------------------------------------------------------------------ simulation
class Book:
    def __init__(self, E):
        self.E, self.qs, self.qp = E, 0.0, 0.0
        self.carry, self.pending = False, None     # pending = carry state ordered, fills next decision
        self.peak, self.maxdd, self.liq = E, 0.0, 0


def daily_funding(fund, day):
    v = fund.get(day)
    return sum(v) if v and len(v) >= 20 else None


def simulate(store, wmap, first, last):
    """Decisions for days first..last (inclusive) and returns for every day whose next close is known.
    Returns (decisions, daily) lists of dicts. Deterministic given the append-only stores."""
    fund, idx, perp, irx = store
    R, c1 = RULES, RULES["c1"]
    lam = 0.5 ** (1 / c1["ewma_halflife_days"])
    books = {k: Book(R["start_equity"]) for k in PFS}
    ew, dec, daily = None, [], []
    # warm-up EWMA on completed days before the first decision (features only, no returns)
    d = min(fund) if fund else first
    while d < first - dt.timedelta(days=1):
        f = daily_funding(fund, d)
        if f is not None:
            ew = f if ew is None else lam * ew + (1 - lam) * f
        d += dt.timedelta(days=1)
    w_last, day = 0.0, first
    while day <= last:
        prev = day - dt.timedelta(days=1)
        fprev = daily_funding(fund, prev)
        if prev not in idx or prev not in perp:
            day += dt.timedelta(days=1)
            continue                                      # no decision without the 00:00 prices
        if fprev is not None:
            ew = fprev if ew is None else lam * ew + (1 - lam) * fprev
        X, P = idx[prev][0], perp[prev]
        f7s = [daily_funding(fund, prev - dt.timedelta(days=k)) for k in range(R["b0k"]["window_days"])]
        f7v = [x for x in f7s if x is not None]
        f7 = sum(f7v) / len(f7v) * 365 if len(f7v) >= 6 else None
        fhat = ew * 365 if ew is not None else None
        rate = [v for dd, v in irx if dd < day]
        tb = rate[-1] / 100 if rate else None
        if day.isoformat() in wmap:
            w, wsrc = wmap[day.isoformat()], "journal"
        else:
            w, wsrc = w_last, "stale"
        w_last = w
        mk, tk = R["maker"], R["taker"]
        rt = 2 * (mk["spot"] + mk["perp"])
        row = dict(date=day.isoformat(), X=X, P=P, f7_ann=f7, fhat_ann=fhat, tbill=tb, w_hybf=w, w_source=wsrc)
        costs = {}
        for k, b in books.items():
            cost = 0.0
            trade_day = False
            if k == "B0K":
                tgt = b.carry if f7 is None else ((f7 > R["b0k"]["enter_above"]) if not b.carry else (f7 > R["b0k"]["stay_above"]))
                if tgt != b.carry:
                    trade_day = True
                    q = R["notional"] * b.E / X
                    cost += (q if tgt else b.qs) * X * (tk["spot"] + tk["perp"])
                    b.qs, b.qp, b.carry = (q, -q, True) if tgt else (0.0, 0.0, False)
                elif b.carry and abs(b.qs * X / (R["notional"] * b.E) - 1) > R["resize_band"]:
                    q = R["notional"] * b.E / X
                    cost += abs(q - b.qs) * X * (tk["spot"] + tk["perp"])
                    b.qs, b.qp = q, -q
            elif k in ("C2B", "ONEBOOK"):
                # fill yesterday's maker order at today's price
                if b.pending is not None:
                    trade_day = True
                    tgt_c = b.pending
                    b.pending = None
                    q = R["notional"] * b.E / X if tgt_c else 0.0
                    cost += abs(q - b.qs) * X * mk["spot"]
                    if k == "C2B":
                        cost += abs(-q - b.qp) * X * mk["perp"]
                        b.qp = -q
                    b.qs, b.carry = q, tgt_c
                elif b.carry and abs(b.qs * X / (R["notional"] * b.E) - 1) > R["resize_band"]:
                    q = R["notional"] * b.E / X
                    cost += abs(q - b.qs) * X * mk["spot"]
                    if k == "C2B":
                        cost += abs(-q - b.qp) * X * mk["perp"]
                        b.qp = -q
                    b.qs = q
                # decide (C1) on the intended state
                if fhat is not None:
                    want = (fhat * c1["h_in_days"] / 365 > rt) if not b.carry else not (fhat * c1["h_out_days"] / 365 < -rt / 2)
                    if want != b.carry:
                        b.pending = want
                if k == "ONEBOOK":
                    tq = (w * b.E - b.qs * X) / X
                    if abs(tq - b.qp) * X > R["perp_band"] * b.E or (w == 0 and b.qs == 0 and b.qp != 0):
                        cost += abs(tq - b.qp) * X * tk["perp"]
                        b.qp = tq
            else:  # HYBK
                tq = w * b.E / X
                if abs(tq - b.qp) * X > R["perp_band"] * b.E or (w == 0 and b.qp != 0):
                    cost += abs(tq - b.qp) * X * tk["perp"]
                    b.qp = tq
            costs[k] = (cost, trade_day)
            row[f"{k}_spot_qty"], row[f"{k}_perp_qty"], row[f"{k}_carry"] = round(b.qs, 6), round(b.qp, 6), int(b.carry)
            row[f"{k}_pending"] = "" if b.pending is None else int(b.pending)
            row[f"{k}_E"] = round(b.E, 4)
        dec.append(row)
        # P&L over the day (needs today's completed candle and funding)
        f = daily_funding(fund, day)
        if day in idx and day in perp and f is not None:
            X1, H = idx[day]
            P1 = perp[day]
            out = dict(date=day.isoformat())
            for k, b in books.items():
                cost, trade_day = costs[k]
                pnl = b.qs * (X1 - X) + b.qp * (P1 - P) - b.qp * P * f
                cash = 0.0
                if k == "C2B" and not b.carry and b.pending is None and not trade_day and tb is not None:
                    cash = b.E * max(0.0, tb - RULES["c3"]["haircut"]) / 365
                S = max(0.0, -b.qp * X)
                coll = b.E - b.qs * X
                if S > 0 and S * (H / X - 1) >= coll - 0.01 * S * H / X:
                    b.liq += 1
                E1 = b.E + pnl + cash - cost
                out[f"{k}_ret"] = E1 / b.E - 1
                out[f"{k}_equity"] = round(E1, 4)
                out[f"{k}_cost"] = round(cost, 4)
                out[f"{k}_funding"] = round(-b.qp * P * f, 4)
                out[f"{k}_liq_flag"] = b.liq
                b.E = E1
            daily.append(out)
        elif day < last:
            break                                         # outcome data missing mid-series: stop (report)
        day += dt.timedelta(days=1)
    return dec, daily


# ------------------------------------------------------------------ commands
def cmd_launch():
    path = os.path.join(HERE, "launch.json")
    if os.path.exists(path):
        print("already launched"); return
    info = dict(launched=dt.datetime.now(UTC).isoformat(timespec="seconds"), rules_hash=rules_hash(),
                first_decision=RULES["first_decision"], verdict=RULES["verdict_date"])
    json.dump(info, open(path, "w"), indent=1)
    print(info)


def cmd_run(now=None):
    now = now or dt.datetime.now(UTC)
    L = json.load(open(os.path.join(HERE, "launch.json")))
    rh = rules_hash()
    if rh != L["rules_hash"]:
        print(f"RULES CHANGED: {rh} != {L['rules_hash']}. FWD-CARRY halted."); sys.exit(2)
    first = dt.date.fromisoformat(L["first_decision"])
    if now.date() < first:
        print("before first decision: fetch only"); fetch(now); return
    fetch(now)
    os.makedirs(LOG, exist_ok=True)
    dpath = os.path.join(LOG, "decisions.csv")
    logged = {}
    if os.path.exists(dpath):
        for r in csv.DictReader(open(dpath)):
            logged[r["date"]] = r
    wmap = hybf_weights()
    for d, r in logged.items():          # decisions already logged keep the hybrid weight they were made with
        wmap[d] = float(r["w_hybf"])
    dec, daily = simulate(load_store(), wmap, first, now.date())
    new = [r for r in dec if r["date"] not in logged]
    for r in new:
        r["backfilled"] = int(r["date"] < now.date().isoformat())
        r["run_at"] = now.isoformat(timespec="seconds")
        r["rules_hash"] = rh
    mism = [r["date"] for r in dec if r["date"] in logged and
            any(str(r[f"{k}_carry"]) != logged[r["date"]][f"{k}_carry"] for k in PFS)]
    if new:
        fields = list(new[0])
        write_header = not os.path.exists(dpath)
        with open(dpath, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            if write_header:
                w.writeheader()
            w.writerows(new)
    if daily:
        with open(os.path.join(LOG, "daily.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(daily[0]))
            w.writeheader()
            w.writerows(daily)
    print(f"logged {len(new)} decisions, {len(daily)} return days; replay mismatches: {mism or 'none'}")
    for r in new:
        print(" ", r["date"], "fhat", r["fhat_ann"], "f7", r["f7_ann"], "w", r["w_hybf"], r["w_source"],
              {k: (r[f'{k}_carry'], r[f'{k}_pending']) for k in PFS})
    if daily:
        print("  equity:", {k: daily[-1][f"{k}_equity"] for k in PFS})


def boot(x, seed, reps, block):
    import numpy as np
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    ms = np.empty(reps)
    for k in range(reps):
        idx = np.empty(n, int)
        idx[0] = rng.integers(n)
        new = rng.random(n) < 1 / block
        st = rng.integers(0, n, n)
        for i in range(1, n):
            idx[i] = st[i] if new[i] else (idx[i - 1] + 1) % n
        ms[k] = x[idx].mean()
    p = float(((ms - x.mean()) >= x.mean()).mean())
    return dict(mean_ann_pct=round(x.mean() * 36500, 3), ci90_pct=[round(float(np.quantile(ms, .05)) * 36500, 3),
                round(float(np.quantile(ms, .95)) * 36500, 3)], p_one_sided=max(p, 1 / reps))


def cmd_evaluate():
    import numpy as np
    rows = list(csv.DictReader(open(os.path.join(LOG, "daily.csv"))))
    R = {k: np.array([float(r[f"{k}_ret"]) for r in rows]) for k in PFS}
    b = RULES["boot"]

    def stats(x):
        eq = np.cumprod(1 + x)
        return dict(total_pct=round((eq[-1] - 1) * 100, 2), sharpe=round(x.mean() / x.std() * math.sqrt(365), 2) if x.std() else None,
                    maxdd_pct=round(float((eq / np.maximum.accumulate(eq) - 1).min()) * 100, 2))
    out = dict(days=len(rows), final=len(rows) >= 364, metrics={k: stats(v) for k, v in R.items()},
               liq_flags={k: int(rows[-1][f"{k}_liq_flag"]) for k in PFS})
    v1 = boot(R["C2B"] - R["B0K"], b["seed"], b["reps"], b["block"])
    v2 = boot(R["ONEBOOK"] - R["HYBK"], b["seed"], b["reps"], b["block"])
    ps = sorted([("V1", v1["p_one_sided"]), ("V2", v2["p_one_sided"])], key=lambda t: t[1])
    holm = {ps[0][0]: min(1, 2 * ps[0][1])}
    holm[ps[1][0]] = max(holm[ps[0][0]], ps[1][1])
    m = out["metrics"]
    v1["passed"] = bool(v1["ci90_pct"][0] > 0 and holm["V1"] < .05 and m["C2B"]["maxdd_pct"] > -5 and out["liq_flags"]["C2B"] == 0)
    v2["passed"] = bool(v2["ci90_pct"][0] > 0 and holm["V2"] < .05 and (m["ONEBOOK"]["sharpe"] or 0) > (m["HYBK"]["sharpe"] or 0)
                        and m["ONEBOOK"]["maxdd_pct"] >= m["HYBK"]["maxdd_pct"] - 2 and out["liq_flags"]["ONEBOOK"] == 0)
    v1["p_holm"], v2["p_holm"] = holm["V1"], holm["V2"]
    out["V1_C2B_vs_B0K"], out["V2_ONEBOOK_vs_HYBK"] = v1, v2
    if not out["final"]:
        out["note"] = "DESCRIPTIVE ONLY: verdict needs 52 weeks (2027-12-21)."
    print(json.dumps(out, indent=1))


def cmd_selftest():
    """Synthetic 120-day path (dates in 2001, never real data): checks accounting invariants."""
    import random
    random.seed(1)
    first = dt.date(2001, 3, 1)
    fund, idx, perp, irx = {}, {}, {}, []
    X = 30000.0
    for i in range(-60, 121):
        d = first + dt.timedelta(days=i)
        fund[d] = [0.10 / 365 / 24 if i < 60 else -0.30 / 365 / 24] * 24
        r = random.gauss(0, 0.03)
        X1 = X * (1 + r)
        idx[d], perp[d] = (X1, X1 * 1.01), X1 * (1 + 0.0002)
        irx.append((d, 4.0))
        X = X1
    w = {(first + dt.timedelta(days=i)).isoformat(): (1.0 if (i // 10) % 2 else 0.0) for i in range(121)}
    dec, daily = simulate((fund, idx, perp, irx), w, first, first + dt.timedelta(days=119))
    assert len(dec) == 120 and len(daily) == 120
    c2b = [r["C2B_carry"] for r in dec]
    assert c2b[0] == 0 and c2b[1] == 1, "maker fill must arrive one day after the entry decision"
    assert c2b[-1] == 0, "carry must exit after funding turns strongly negative"
    # one-book delta equals the hybrid's: spot + perp qty = w*E/X at decision
    for r in dec[5:]:
        tot = r["ONEBOOK_spot_qty"] + r["ONEBOOK_perp_qty"]
        assert abs(tot * r["X"] - r["w_hybf"] * r["ONEBOOK_E"]) <= 0.021 * r["ONEBOOK_E"], "one-book delta far from the hybrid's"
    # funding sign: in-carry books gain on positive funding days
    assert any(x["C2B_funding"] > 0 for x in daily[:50])
    print("selftest ok:", {k: daily[-1][f"{k}_equity"] for k in PFS})


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    dict(launch=cmd_launch, run=cmd_run, evaluate=cmd_evaluate, selftest=cmd_selftest)[cmd]()
