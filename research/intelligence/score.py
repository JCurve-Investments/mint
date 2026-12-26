"""live/scorecard.json: the prediction and learning scorecards. Past and new days are never mixed and nothing is annualised."""
import json, math, os
import numpy as np
import core as C, forecast as F, learner as L, measure as M

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = {"btc": "Bitcoin", "gold": "Gold"}
PLAIN = {"stormy": "when the swing is above its usual level", "young": "in the first 10 days of a trend", "weak": "when the trend is weak", "losing": "after 120 days in which following the trend lost", "always": "at all times, because the trend may have died"}


def lines(name):
    import live
    return live.rows_of(name)


def plain(k): c, a = k.split("/"); return f"Hold {'half as much' if a == 'less' else '15% more'} {PLAIN[c]}"


def forward(P, first):
    """Logged forecasts, only those written in time, against what came."""
    out = {}; log = [r for r in lines("forecasts") if r["in_time"]]
    for a, (days, p) in P.items():
        R = {r["made_at"]: r for r in log if r["asset"] == a and r["made_at"] in set(days)}; at = {d: i for i, d in enumerate(days)}
        A = F.all_of(a, days, p); pool = []
        for n in ("direction", "risk", "continuation", "false_start", "expected_profit"):
            X = A[n]; t = np.asarray(X["t"], int); m, b, sp = (np.full(len(t), np.nan) for _ in range(3))
            for i, k in enumerate(t):
                s = R.get(days[k], {}).get("says", {}).get(n)
                if s and s["mint"] is not None: m[i], b[i], sp[i] = s["mint"], s["base"], s["speaks"]
            y = np.where(np.isfinite(m), np.asarray(X["y"], float), np.nan); ok = np.isfinite(y)
            sep = len(np.unique(np.asarray(X["trade"])[ok])) if "trade" in X else int(ok.sum() // X["sep"])
            o = out[a, n] = dict(n_separate=sep, value=None, error=None)
            if sep >= 20 and np.std((m - b)[ok]) > 0:
                Q = dict(X, mint=m, base=b, y=y); r = M.probability(Q, ok)[0]; o.update(value=round(r["link"], 3), error=round(max(r["link_error"], 1 / math.sqrt(sep)), 3), skill=round(r["skill"], 4))
            if n != "expected_profit": pool.append((m[ok], b[ok], y[ok], np.full(ok.sum(), 1 / max(ok.sum(), 1))))
            g = ((y - b) ** 2 - (y - m) ** 2)[ok & (sp == 1)]; o.update(spoke=int((sp[ok] == 1).sum()), rows=int(ok.sum()), gain_when_speaking=float(g.mean()) if len(g) else None)
        n = sum(len(x[0]) > 0 for x in pool); q = [np.concatenate([x[i] for x in pool]) for i in range(4)]
        out[a, "calibration"] = dict(n_separate=min((out[a, k]["n_separate"] for k in ("direction", "risk")), default=0), value=None)
        if out[a, "calibration"]["n_separate"] >= 20: out[a, "calibration"].update(value=round(M.gap(q[0], q[2], q[3]), 3), baseline=round(M.gap(q[1], q[2], q[3]), 3))
        X = A["magnitude"]; k = [at[d] for d in sorted(R) if np.isfinite(X["y"][at[d]]) and None not in R[d]["says"]["magnitude"]["mint"]]; o = out[a, "magnitude"] = dict(n_separate=len(k) // 5, value=None, error=None)
        if len(k) >= 100:
            y = X["y"][k]; m, b = (np.array([R[days[i]]["says"]["magnitude"][z] for i in k], float) for z in ("mint", "base")); d = F.pinball(y, b) - F.pinball(y, m); s = F.pinball(y, b).mean()
            u = d[:len(d) // 5 * 5].reshape(-1, 5).mean(1); o.update(value=round(d.mean() / s, 3), error=round(u.std(ddof=1) / math.sqrt(len(u)) / s, 3), inside80=round(float((y <= m[:, 1]).mean()), 3))
        speak = [out[a, n] for n in ("direction", "risk", "continuation", "false_start", "expected_profit")]
        out[a, "silence"] = dict(n_separate=sum(x["spoke"] for x in speak), value={n: x["gain_when_speaking"] for n, x in zip(("direction", "risk", "continuation", "false_start", "expected_profit"), speak)}, spoke_share=round(sum(x["spoke"] for x in speak) / max(1, sum(x["rows"] for x in speak)), 2))
    return out


def verdict(s, f, months, z):
    """Words of the test standard. 'confirmed' and 'no' only at a planned look, from new days alone."""
    if not f or f.get("value") is None or s["minimum"] is None or s["score"] not in ("link", "skill"): return "tracked only, no useful level can be reached" if s["minimum"] is None else "collecting"
    if months not in (12, 24, 36) or f["n_separate"] < (100 if s["horizon"].startswith(("5", "10")) else 20): return "collecting"
    v, e = f["value"], f["error"]
    if v - z * e > 0 and v >= s["minimum"] and (s["score"] == "link" or .75 <= f["inside80"] <= .85): return "confirmed"
    if v + 1.645 * e < s["minimum"]: return "no"
    return "lead" if .5 * math.erfc(-v / e / math.sqrt(2)) >= .8 else "cannot tell"


def news():
    """MINT's live news forecasts, new days only: separate windows, right or wrong against always saying the commoner side."""
    import live, forecast as _      # noqa: F401
    cfg = live.config()
    if not cfg: return None
    try: E = json.loads(live.raw(live.NEWS))
    except Exception as e: return dict(error=str(e)[:100])
    E = E.get("events", E) if isinstance(E, dict) else E; out = {}
    for name in ("Bitcoin", "Gold"):
        free, n, hit, up = "", 0, 0, 0
        for e in sorted((x for x in E if x.get("asset") == name and str(x.get("first_seen", "")) >= cfg["first"]), key=lambda x: x["first_seen"]):
            r, p = (e.get("outcome") or {}).get("result") or {}, e.get("prediction") or {}
            if not r.get("final") or r.get("verdict") not in ("hit", "miss", "partial") or e["first_seen"] < free: continue
            t = live.dt.datetime.fromisoformat(e["first_seen"].replace("Z", "+00:00")); free = (t + live.dt.timedelta(hours=float(r.get("window_hours") or 24))).isoformat()
            ok = r["verdict"] != "miss"; n += 1; hit += ok; up += (p.get("direction") == "up") == ok
        out[name] = dict(separate=n, right=hit, best_one_word=max(up, n - up), minimum="100 separate forecasts before any verdict")
    return out


def account(rows):
    out = []
    for k, name in (("frozen", "Best MINT, frozen twin"), ("adaptive", "Adaptive shadow"), ("placebo", "Learner without information"), ("fixed", "Best MINT at the shadow's average size, no learning"), ("cash", "T-bills")):
        e = np.cumprod([1.] + [1 + r[k] for r in rows]); out.append(dict(name=name, start=10000, value_10000=round(10000 * e[-1], 2), return_pct=round(100 * (e[-1] - 1), 3), max_fall_pct=round(100 * float((1 - e / np.maximum.accumulate(e)).max()), 2)))
    return out


def shadow(D, first, months):
    """The adaptive shadow against its twin and both controls, whole months only. A verdict only at 12, 24 and 36 months."""
    M_ = {}
    for r in D: M_.setdefault(r["day"][:7], []).append(r)
    k = sorted(M_)[:months]; g = lambda c: np.array([sum(r["adaptive"] - r[c] for r in M_[m]) for m in k]) * 100      # noqa: E731
    out = dict(whole_months=months, points_over={c: round(float(g(c).sum()), 3) for c in ("frozen", "placebo", "fixed")} if k else None, verdict="collecting")
    if months in (12, 24, 36):
        x = g("frozen"); se = x.std(ddof=1) * math.sqrt(len(x)); z = x.sum() / se if se > 0 else 0.
        bad = sum(bool(r["remark"]) for r in D) > .05 * len(D)
        out["verdict"] = "no verdict: too many days with a remark" if bad else "confirmed" if z >= 2.13 and g("placebo").sum() > 0 and g("fixed").sum() > 0 else \
            "no" if x.sum() + 1.645 * se < .5 * months / 12 else "lead" if .5 * math.erfc(-z / math.sqrt(2)) >= .8 else "cannot tell"
    return out


def card(cfg, P=None, T=None):
    S = json.load(open(f"{HERE}/standards.json")); A = json.load(open(f"{HERE}/abilities.json")) if os.path.exists(f"{HERE}/abilities.json") else []
    D = lines("daily"); f = forward(P, cfg["first"]) if cfg and P else {}
    months = 0
    if cfg and D:
        a, b = cfg["first"], D[-1]["day"]; months = (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7]) + (int(b[8:]) >= 28 and int(a[8:]) == 1)
    rows = []
    for s in S["rows"]:
        x = f.get((s["asset"], s["id"]))
        rows.append(dict(capability=s["capability"], asset=ASSET[s["asset"]], question=s["question"], horizon=s["horizon"], metric=s["minimum_text"], baseline_name=s["baseline"], past=s["past"],
                         forward=(x or dict(value=None, n_separate=0)) | dict(needed=s["years_to_confirm"] and f"about {s['years_to_confirm']:.0f} years at the minimum level", next_look=next((f"after {m} months" for m in S["looks_months"] if m > months), "none left")),
                         minimum=s["minimum"], verdict=verdict(s, x, months, S["z_per_look"]) if cfg else "not started", money_value=s["money"]))
    less = []
    if T:
        for a in T:
            Z = T[a]["adaptive"]
            for k, l in Z["lessons"].items():
                p, e = L.belief(Z, l); last = next((j for j in reversed(Z["journal"]) if j["lesson"] == k), None); on = k == Z["active"]; c, act = k.split("/")
                less.append(dict(id=f"{a}/{k}", asset=ASSET[a], plain=plain(k), learned_on=l["since"], evidence=f"{l['acts']} days in {l['trades']} trades, chance of being useful {p:.0%}" if c != "always" else f"chance that the trend has died {p:.0%}",
                                 would_change=f"size x {1 + (Z['size'] - 1 if on else 0):.3g} now, x {L.ACTIONS[act]} at full strength", expected_points_a_year=round(100 * e, 2) if c != "always" else None, stage=l["state"] if l["acts"] >= 100 else "insufficient evidence",
                                 new_evidence=dict(days=l["tn"] if on else 0, gain=round(100 * l["tg"], 3) if on else None, chance_positive=round(L.trial_belief(Z, l), 2) if on else None), last_event=last and f"{last['date']}: {last['event']}, {last['why']}"))
    note = "The daily record has not started. It needs AP's yes. Past figures describe known years and prove nothing." if not cfg else \
        f"First scored day {cfg['first']}. Past figures describe known years; only the 'forward' figures count, and they are never turned into a yearly rate."
    import live
    faults = lines("faults")
    return dict(as_of=D[-1]["day"] if D else None, status=("not started" if not cfg else f"running since {cfg['first']}" if D else f"first day {cfg['first']}"), note=note, prediction=rows,
                learning=dict(lessons=less, health={ASSET[a]: L.word(T[a]["adaptive"]) for a in T} if T else None, accounts=account(D) if D else [], shadow=shadow(D, cfg["first"], months) if D else None, abilities=A, trades_reviewed=len(faults), mistakes=sum(r["word"] == "mistake" for r in faults)),
                live_news=news() if cfg and P else None, days=len(D), days_with_remark=sum(bool(r["remark"]) for r in D))
