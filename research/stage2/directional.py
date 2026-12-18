"""MINT Stage 2, part B: does news intelligence give a TRADABLE direction, after costs, vs the Stage 1 market-state
benchmark? READ-ONLY research.

Out-of-sample design (fixed before looking at December results):
  TRAIN/SELECT  events detected before 2026-12-01: every rule and the combined model are chosen here only.
  TEST          events detected 2026-12-01 onward: evaluated once with the frozen choice.
Trade  enter 5 minutes after MINT's detection (MINT runs every 5 minutes), exit after H. One trade per 2-hour episode
       (first event with a direction). Cost 0.18% per round trip (Stage 1 assumption). No funding (holds <= 48 h; small).
Chance hit rates from shuffling the directions among episodes of the same asset (keeps any bias and the drift).
"""
import importlib.util, pickle, random, collections, json, warnings
import numpy as np
import pandas as pd
from datetime import timedelta, datetime, timezone
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

D = "research/"
spec = importlib.util.spec_from_file_location("es", D + "stage2/event_study.py"); es = importlib.util.module_from_spec(spec); spec.loader.exec_module(es)
spec = importlib.util.spec_from_file_location("bt", D + "stage1/backtest.py"); bt = importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
R = es.R
SPLIT = datetime(2026, 12, 1, tzinfo=timezone.utc)
COST = 0.0018
ENTRY_DELAY = timedelta(minutes=5)
HS = {"15 min": 15, "1 h": 60, "4 h": 240, "12 h": 720, "24 h": 1440, "48 h": 2880}
rng = random.Random(11)

# ---- Stage 1 market-state features at detection time (hourly, last completed bar) + frozen Stage 1 logistic
FEAT = {}; MS = {}
for a, sym in (("Bitcoin", "PF_XBTUSD"), ("Gold", "PF_PAXGUSD")):
    df, _ = bt.build(sym); x = bt.features(df); FEAT[a] = x
    fr, _f = bt.labels(df, 24); y = (fr > 0).astype(float); X = x[bt.FEATS].values
    valid = np.isfinite(X).all(1) & np.isfinite(fr)
    tr = np.where(valid & np.asarray(df.index + pd.Timedelta(hours=24) < pd.Timestamp(SPLIT)))[0]
    sc = StandardScaler().fit(X[tr]); m = LogisticRegression(C=0.01, max_iter=500).fit(sc.transform(X[tr]), y[tr])
    MS[a] = (sc, m)


def mstate(a, t):
    x = FEAT[a]; i = x.index.searchsorted(t.replace(minute=0, second=0, microsecond=0)) - 1   # last COMPLETED hourly bar
    if i < 0: return None
    v = x[bt.FEATS].iloc[i].values
    return v if np.isfinite(v).all() else None


def episodes(rows, dir_key):
    seen, out = set(), []
    for r in sorted(rows, key=lambda r: r["t_det"]):
        if r["cluster"] in seen or r.get(dir_key) not in (1, -1): continue
        seen.add(r["cluster"]); out.append(r)
    return out


def outcome(r, mins):
    t = r["t_det"] + ENTRY_DELAY
    return es.ret(r["asset"], t, t + timedelta(minutes=mins))


def evaluate(eps, side_fn, mins, n_perm=2000):
    data = [(r, side_fn(r), outcome(r, mins)) for r in eps]
    data = [(r, s, x) for r, s, x in data if s in (1, -1) and np.isfinite(x)]
    if len(data) < 8: return {"n": len(data)}
    s = np.array([d[1] for d in data]); x = np.array([d[2] for d in data]); a = [d[0]["asset"] for d in data]
    hit = float(((s * x) > 0).mean()); net = s * x - COST
    by = collections.defaultdict(list)
    for i, aa in enumerate(a): by[aa].append(i)
    null = []
    for _ in range(n_perm):
        sp = s.copy()
        for idx in by.values():
            v = sp[idx].copy(); rng.shuffle(v); sp[idx] = v
        null.append(((sp * x) > 0).mean())
    boots = [np.mean(net[[rng.randrange(len(net)) for _ in net]]) for _ in range(2000)]
    return {"n": len(data), "hit": round(hit, 3), "chance": round(float(np.mean(null)), 3), "p": round(float(np.mean(np.array(null) >= hit)), 3),
            "gross_pct": round(100 * float((s * x).mean()), 3), "net_pct": round(100 * float(net.mean()), 3),
            "net_ci95_pct": [round(100 * float(np.percentile(boots, 2.5)), 3), round(100 * float(np.percentile(boots, 97.5)), 3)]}


def ms_side(r):
    v = mstate(r["asset"], r["t_det"])
    if v is None: return None
    sc, m = MS[r["asset"]]; p = m.predict_proba(sc.transform([v]))[0, 1]
    return 1 if p > 0.5 else -1


def momentum_side(r):
    v = mstate(r["asset"], r["t_det"]); return None if v is None else (1 if v[bt.FEATS.index("r24")] > 0 else -1)


STRATS = {
    "MINT final direction": ("mint_dir", lambda r: r["mint_dir"]),
    "AI (LLM) direction": ("llm_dir", lambda r: r["llm_dir"]),
    "always down (Stage 1 baseline)": ("llm_dir", lambda r: -1),
    "momentum 24h (Stage 1 baseline)": ("llm_dir", momentum_side),
    "market-state logistic (Stage 1 frozen)": ("llm_dir", ms_side),
}
# abstention filters: chosen ONLY on the training period
FILTERS = {
    "all": lambda r: True,
    "AI impact high": lambda r: r["impact"] == "high",
    "detected within 1 h": lambda r: r["lag_h"] <= 1,
    "impact high AND within 1 h": lambda r: r["impact"] == "high" and r["lag_h"] <= 1,
    "AI confidence high": lambda r: r["llm_conf"] == "high",
    "alerted only": lambda r: r["state"] == "alerted",
}

if __name__ == "__main__":
    live = [r for r in R if not r["rejudged"]]
    tr = [r for r in live if r["t_det"] < SPLIT]; te = [r for r in live if r["t_det"] >= SPLIT]
    print(f"live events {len(live)} | train/select {len(tr)} ({len(episodes(tr,'llm_dir'))} episodes) | test {len(te)} ({len(episodes(te,'llm_dir'))} episodes)")
    print("\n== B0. Reverse-causality check for 'AI impact high' (abnormal |move| ratio)")
    hi = [r for r in R if r["impact"] == "high"]
    for nm, anc, s, m in (("1h BEFORE publication", "t_pub", -60, 60), ("first hour after publication", "t_pub", 0, 60),
                          ("first hour AFTER DETECTION (tradable)", "t_det", 5, 60), ("1-24h after detection", "t_det", 65, 1380)):
        print(f"  {nm:40s}", es.abn_ratio(hi, anc, s, m))
    hi_late = [r for r in hi if r["lag_h"] >= 1]
    print("  high-impact detected >=1h late: 1h before detection", es.abn_ratio(hi_late, "t_det", -60, 60), "| 1h after", es.abn_ratio(hi_late, "t_det", 5, 60))

    print("\n== B1. TRAIN period: direction value by horizon (all episodes) - used to pick horizon and filter")
    for hn, mins in HS.items():
        row = []
        for k, (dk, fn) in STRATS.items():
            ev = evaluate(episodes(tr, dk), fn, mins); row.append(f"{k.split(' (')[0][:22]}: hit {ev.get('hit')} (ch {ev.get('chance')}) net {ev.get('net_pct')}%")
        print(f"  {hn:6s} | " + " | ".join(row))
    # selection on TRAIN: (strategy, filter, horizon) with best net mean, needs >= 15 episodes and positive lower CI? -> use net mean > 0
    best = None
    for k in ("MINT final direction", "AI (LLM) direction"):
        dk, fn = STRATS[k]
        for fnm, flt in FILTERS.items():
            for hn, mins in HS.items():
                ev = evaluate(episodes([r for r in tr if flt(r)], dk), fn, mins, n_perm=200)
                if ev.get("n", 0) >= 15 and ev["net_pct"] > 0 and (best is None or ev["net_pct"] > best[3]["net_pct"]):
                    best = (k, fnm, hn, ev)
    print("\n== B2. Selected on TRAIN only:", best[:3] if best else "NOTHING with positive net -> frozen choice is 'do not trade'", best[3] if best else "")
    print("\n== B3. TEST (December, untouched): frozen selection vs benchmarks at the same horizon")
    hn = best[2] if best else "24 h"; mins = HS[hn]
    if best:
        k, fnm, _, _ = best; dk, fn = STRATS[k]
        print(f"  SELECTED {k} | {fnm} | {hn}:", evaluate(episodes([r for r in te if FILTERS[fnm](r)], dk), fn, mins))
    for k, (dk, fn) in STRATS.items():
        print(f"  {k:40s} all episodes, {hn}:", evaluate(episodes(te, dk), fn, mins))
    print("\n== B4. TEST, every filter x AI direction at 24 h (exploratory, not selected)")
    for fnm, flt in FILTERS.items():
        print(f"  {fnm:28s}", evaluate(episodes([r for r in te if flt(r)], "llm_dir"), STRATS['AI (LLM) direction'][1], 1440))

    # ---- B5. combined model: market state + news features, trained on TRAIN episodes, evaluated on TEST
    def feats(r):
        v = mstate(r["asset"], r["t_det"])
        if v is None or r["llm_dir"] not in (1, -1): return None
        pre = es.ret(r["asset"], r["t_pub"], r["t_det"]); pre = 0.0 if not np.isfinite(pre) else pre
        news = [r["llm_dir"], r["mint_dir"] or 0, 1.0 * (r["impact"] == "high"), 1.0 * (r["llm_conf"] == "high"), min(r["lag_h"], 24) / 24,
                pre * r["llm_dir"], 1.0 * (r["asset"] == "Gold")]
        return np.concatenate([v, news])
    for mins, hn in ((240, "4 h"), (1440, "24 h")):
        def xy(rows):
            X, Y, M = [], [], []
            for r in episodes(rows, "llm_dir"):
                f = feats(r); o = outcome(r, mins)
                if f is not None and np.isfinite(o): X.append(f); Y.append(1.0 * (o > 0)); M.append((r, o))
            return np.array(X), np.array(Y), M
        Xtr, Ytr, _ = xy(tr); Xte, Yte, Mte = xy(te)
        out = {}
        for nm, cols in (("market only", slice(0, 9)), ("news only", slice(9, None)), ("market + news", slice(None))):
            sc = StandardScaler().fit(Xtr[:, cols]); m = LogisticRegression(C=0.1, max_iter=500).fit(sc.transform(Xtr[:, cols]), Ytr)
            p = m.predict_proba(sc.transform(Xte[:, cols]))[:, 1]; clim = Ytr.mean()
            bss = 1 - np.mean((p - Yte) ** 2) / np.mean((clim - Yte) ** 2)
            side = np.where(p > 0.5, 1, -1); o = np.array([mm[1] for mm in Mte]); net = side * o - COST
            out[nm] = {"train_n": len(Ytr), "test_n": len(Yte), "brier_skill": round(float(bss), 3), "hit": round(float(((side * o) > 0).mean()), 3), "net_pct": round(100 * float(net.mean()), 3)}
        print(f"\n== B5. Combined model, horizon {hn} (trained before Dec 1, tested Dec):"); [print("  ", k, v) for k, v in out.items()]
