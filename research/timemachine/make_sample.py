#!/usr/bin/env python3
"""Build SAMPLE replay files for the Time Machine viewer (docs/timemachine/sample_*.json).

SAMPLE ONLY: real daily closing prices (Yahoo Finance) + a deliberately simple illustrative rule
(three trend factors and a volatility factor, quarterly refits). It is NOT a MINT result, uses
approximate costs (0.18% per round trip, no funding) and exists only so the viewer can be designed
before the real simulation (threads T1/T2/T7) writes replay_btc.json / replay_gold.json.
Every quantity at date t uses only prices up to t (no look-ahead), so the viewer's no-future rules
can be exercised honestly.
"""
import json, math, sys, time, urllib.request, datetime as dt
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "docs" / "timemachine"
COST = 0.18          # % per round trip
H = 20               # learning horizon (days) for the refit target
START = "2020-01-01" # replay start (2019 = warm-up)

ASSETS = {
    "btc": dict(symbol="BTC-USD", asset="Bitcoin", instrument="BTC-USD daily close (Yahoo)", target_vol=0.35),
    "gold": dict(symbol="GC=F", asset="Gold", instrument="Gold futures GC=F daily close (Yahoo)", target_vol=0.12),
}
FACTORS = [
    dict(id="trend_1m", name="1-month trend", plain="price change over the last month"),
    dict(id="trend_3m", name="3-month trend", plain="price change over the last 3 months"),
    dict(id="trend_12m", name="12-month trend", plain="price change over the last year"),
    dict(id="calm", name="Calm market", plain="volatility below its own 1-year average"),
]
REGIME = ["Rising", "Falling", "Sideways", "Very volatile"]


def fetch(symbol):
    p1 = int(dt.datetime(2018, 1, 1).timestamp()); p2 = int(time.time())
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1={p1}&period2={p2}&interval=1d"
    j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=30))
    r = j["chart"]["result"][0]
    out = []
    for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
        if c:
            d = time.strftime("%Y-%m-%d", time.gmtime(t))
            if out and out[-1][0] == d: out[-1] = (d, c)
            else: out.append((d, c))
    return out


def std(x):
    m = sum(x) / len(x); return math.sqrt(sum((v - m) ** 2 for v in x) / max(1, len(x) - 1))


def build(key, cfg):
    px = fetch(cfg["symbol"])
    dates = [d for d, _ in px]; p = [c for _, c in px]
    n = len(p); ann = 365 if key == "btc" else 252
    lr = [0.0] + [math.log(p[i] / p[i - 1]) for i in range(1, n)]
    m1, m3, m12 = (21 if key == "gold" else 30), (63 if key == "gold" else 91), (252 if key == "gold" else 365)
    vol = [None] * n; feat = [None] * n; regime = [None] * n
    for i in range(m12 + 1, n):
        v = std(lr[i - 30:i + 1]) * math.sqrt(ann); vol[i] = v
        vy = [x for x in vol[i - m12:i] if x]
        calm = 1.0 if vy and v < sum(vy) / len(vy) else -1.0
        f = [math.log(p[i] / p[i - m1]), math.log(p[i] / p[i - m3]), math.log(p[i] / p[i - m12])]
        f = [x / (v + 1e-9) for x in f] + [calm]
        feat[i] = f
        r6 = p[i] / p[i - (126 if key == "gold" else 182)] - 1
        vq = sorted(vy); hi = vq[int(.8 * len(vq))] if vq else 9
        regime[i] = 3 if v > hi else (0 if r6 > .1 else 1 if r6 < -.1 else 2)
    s0 = dates.index(next(d for d in dates if d >= START))

    def fit(end):  # weights from data strictly before `end` whose H-day outcome is known by `end`
        rows = [(feat[i], math.log(p[i + H] / p[i])) for i in range(m12 + 1, end - H) if feat[i]]
        w = []
        for k in range(len(FACTORS)):
            xs = [r[0][k] for r in rows]; ys = [r[1] for r in rows]
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys)); vx = sum((a - mx) ** 2 for a in xs)
            w.append(cov / vx if vx else 0.0)
        tot = sum(abs(x) for x in w) or 1
        return [round(x / tot, 3) for x in w], len(rows)

    def score(w, i): return sum(a * b for a, b in zip(w, feat[i]))

    PRIOR = [0.25, 0.35, 0.30, 0.10]   # starting rules: mostly trend, a little 'calm market'
    def shrink(fw):                    # proposals stay close to the prior (heavy shrinkage, as planned for V2)
        w = [0.7 * a + 0.3 * b for a, b in zip(PRIOR, fw)]; tot = sum(abs(x) for x in w) or 1
        return [round(x / tot, 3) for x in w]
    _, n0 = fit(s0)
    w_frozen = list(PRIOR)
    w_live = list(PRIOR)
    checkpoints = [dict(id="c0", date=dates[s0], kind="start", before=None, proposed=dict(zip([f["id"] for f in FACTORS], w_frozen)),
                        adopted=True, evidence=dict(n=n0, note="Starting weights set before the replay (illustrative prior)."),
                        summary="Starting rules: mostly trend-following. The frozen twin keeps these forever.")]
    weights = [dict(date=dates[s0], w=dict(zip([f["id"] for f in FACTORS], w_live)))]
    # scale: expected 20-day return per unit score, re-estimated at checkpoints from past data only
    def calib(w, end):
        xs, ys = [], []
        for i in range(m12 + 1, end - H):
            if feat[i]: xs.append(score(w, i)); ys.append(math.log(p[i + H] / p[i]))
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        b = sum((a - mx) * (c - my) for a, c in zip(xs, ys)) / (sum((a - mx) ** 2 for a in xs) or 1)
        res = std([c - (my + b * (a - mx)) for a, c in zip(xs, ys)])
        return max(b, 0.0), res
    beta, resid = calib(w_live, s0); beta_f, _ = calib(w_frozen, s0)

    eq = {"learn": 1.0, "frozen": 1.0, "bh": 1.0}; pos = {"learn": 0.0, "frozen": 0.0}
    days, trades, decisions, missed = [], [], [], []
    open_t = None; last_q = (dates[s0][:4], (int(dates[s0][5:7]) - 1) // 3)
    TH = 0.15
    for i in range(s0, n):
        d = dates[i]
        if i > s0:
            r = p[i] / p[i - 1] - 1
            for k in ("learn", "frozen"): eq[k] *= 1 + pos[k] * r
            eq["bh"] *= 1 + r
        q = (d[:4], (int(d[5:7]) - 1) // 3)
        if q != last_q:  # quarterly learning checkpoint
            last_q = q
            fw, nn = fit(i); prop = shrink(fw)
            # validate: would the proposal have beaten current weights over the last quarter (data already known)?
            def ret(w):
                tot = 0.0
                for j in range(max(s0, i - 63 - H), i - H):
                    s = score(w, j); tot += (1 if s > TH else -1 if s < -TH else 0) * math.log(p[j + H] / p[j])
                return tot
            gain = (ret(prop) - ret(w_live)) / H   # overlapping 20-day windows -> approx. non-overlapping return
            ok = gain > 0.02
            cid = f"c{len(checkpoints)}"
            checkpoints.append(dict(id=cid, date=d, kind="checkpoint", before=dict(zip([f["id"] for f in FACTORS], w_live)),
                                    proposed=dict(zip([f["id"] for f in FACTORS], prop)), adopted=ok,
                                    evidence=dict(n=nn, test_gain_pct=round(gain * 100, 2), threshold_pct=2.0,
                                                  note="Proposal re-fitted on all past data; tested on the most recent quarter whose outcomes were already known."),
                                    summary=("Adopted: the proposal did better on recent, already-known data by more than the 2% bar."
                                             if ok else "Not adopted: the improvement on recent data was below the 2% bar, so the rules stay as they are.")))
            if ok:
                w_live = prop; beta, resid = calib(w_live, i)
                weights.append(dict(date=d, w=dict(zip([f["id"] for f in FACTORS], w_live))))
        # decisions (at close of day i, applied from next day)
        size = min(1.0, cfg["target_vol"] / (vol[i] or 1))
        for k, w in (("learn", w_live), ("frozen", w_frozen)):
            s = score(w, i); sgn = 1 if s > TH else -1 if s < -TH else 0
            cur = (pos[k] > 0) - (pos[k] < 0)
            if sgn == cur: continue           # keep the position (and its size) until the signal changes
            tgt = sgn * size
            if True:
                eq[k] *= 1 - abs(tgt - pos[k]) * COST / 200
                if k == "learn":
                    s_l = s
                    if open_t and (tgt == 0 or (tgt > 0) != (open_t["side"] == "long")):
                        open_t.update(exit_date=d, exit_price=round(p[i], 2))
                        g = (p[i] / open_t["entry_price"] - 1) * (1 if open_t["side"] == "long" else -1)
                        open_t["net_pct"] = round((g * 100 - COST) * open_t["size"], 2)
                        open_t["gross_pct"] = round(g * 100 * open_t["size"], 2)
                        open_t["days_held"] = i - open_t["_i"]
                        trades.append(open_t); open_t = None
                    if tgt != 0 and open_t is None:
                        contrib = {FACTORS[k2]["id"]: round(w_live[k2] * feat[i][k2], 3) for k2 in range(len(FACTORS))}
                        # expected net = shrunk average of past closed trades on the same side (only trades already closed)
                        side = "long" if tgt > 0 else "short"
                        past = [u["net_pct"] / u["size"] for u in trades if u["side"] == side]
                        k0 = 10; prior = 0.5
                        mu = (sum(past) + k0 * prior) / (len(past) + k0)
                        sd = std(past) if len(past) >= 5 else 10.0
                        exp = mu * size
                        rng = 1.64 * sd * size
                        open_t = dict(id=f"T{len(trades) + 1:03d}", side="long" if tgt > 0 else "short", entry_date=d,
                                      entry_price=round(p[i], 2), size=round(size, 2), score=round(s, 3), regime=regime[i],
                                      contributions=contrib, expected_net_pct=round(exp, 2), evidence_n=len(past),
                                      expected_range=[round(exp - rng, 2), round(exp + rng, 2)], cost_pct=round(COST * size, 2),
                                      vol_pct=round(vol[i] * 100, 1), _i=i)
                        decisions.append(dict(date=d, action=open_t["side"], trade=open_t["id"]))
                    elif tgt == 0:
                        decisions.append(dict(date=d, action="flat"))
                pos[k] = tgt
        if pos["learn"] == 0 and i + H < n and i % 5 == 0:
            mv = p[i + H] / p[i] - 1
            if abs(mv) > 2.2 * (vol[i] or 1) * math.sqrt(H / ann):
                missed.append(dict(date=d, reveal_date=dates[i + H], move_pct=round(mv * 100, 1), score=round(score(w_live, i), 3),
                                   reason=f"Signal {score(w_live, i):+.2f} was inside the ±{TH} no-trade band."))
        days.append([d, round(p[i], 2), round(eq["learn"] * 10000, 1), round(eq["frozen"] * 10000, 1), round(eq["bh"] * 10000, 1),
                     regime[i], round(pos["learn"], 2)])
    # grades + lessons (lesson evidence uses only trades closed by the exit date)
    for t in trades:
        t.pop("_i", None)
        lo, hi = t["expected_range"]; sound = t["expected_net_pct"] > t["cost_pct"] and t["evidence_n"] >= 10 and abs(t["score"]) >= 0.2
        if t["net_pct"] < lo: g = "wrong"
        elif t["net_pct"] > 0: g = "sound_good" if sound else "weak_lucky"
        else: g = "sound_unlucky" if sound else "weak_poor"
        t["grade"] = g
        same = [u for u in trades if u["exit_date"] <= t["exit_date"] and u["regime"] == t["regime"] and u["side"] == t["side"]]
        avg = sum(u["net_pct"] for u in same) / len(same)
        t["evidence"] = dict(label=f"{t['side'].title()} trades in '{REGIME[t['regime']]}' markets", n=len(same), avg_net_pct=round(avg, 2),
                             won=sum(u["net_pct"] > 0 for u in same))
        nxt = next((c for c in checkpoints[1:] if c["date"] > t["exit_date"]), None)
        t["next_checkpoint"] = nxt["id"] if nxt else None
    if open_t: open_t.pop("_i", None); open_t["open"] = True; trades.append(open_t)
    return dict(
        meta=dict(kind="sample", schema=1, asset=cfg["asset"], instrument=cfg["instrument"], generated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  start=dates[s0], end=dates[-1], capital=10000,
                  notice="Real prices, but an illustrative rule — not a MINT result. Costs approximate (0.18% per round trip, no funding).",
                  learning="Quarterly refit; adopted only if better on recent already-known data by > 2%.", no_trade_band=TH, horizon_days=H),
        factors=FACTORS, regimes=REGIME, days=days, weights=weights, checkpoints=checkpoints, trades=trades,
        decisions=decisions, missed=missed)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k, cfg in ASSETS.items():
        r = build(k, cfg)
        (OUT / f"sample_{k}.json").write_text(json.dumps(r, separators=(",", ":")))
        t = r["trades"]; d = r["days"][-1]
        print(k, len(r["days"]), "days", len(t), "trades", len(r["checkpoints"]), "checkpoints",
              sum(c["adopted"] for c in r["checkpoints"][1:]), "adopted", len(r["missed"]), "missed",
              "final learn/frozen/bh", d[2], d[3], d[4])
