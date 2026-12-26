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


def forward(P, cfg, until=None):
    """Logged forecasts against what came. Only forecasts written before their window began count; at a look, only windows that ended before `until`."""
    out, first = {}, cfg["first"]
    for a, (days, p) in P.items():
        if until: k = [i for i, d in enumerate(days) if d < until]; days, p = [days[i] for i in k], p[k]
        at = {d: i for i, d in enumerate(days)}; R = {}
        for r in lines("forecasts"):
            i = at.get(r["made_at"])
            if r["asset"] != a or i is None or r["made_at"] < first or i + 1 >= len(days): continue
            if r["logged"] < days[i + 1] + ("T00:00" if a == "btc" else "T18:00"): R[r["made_at"]] = r
        wanted = [d for d in days[:-1] if d >= first]; missing = 1 - len(R) / len(wanted) if wanted else 0.
        A = F.all_of(a, days, p); on, _ = C.trend(a, days, p); pool, base = [], []
        for n in ("direction", "risk", "continuation", "false_start", "expected_profit"):
            X = A[n]; t = np.asarray(X["t"], int); m, b, sp = (np.full(len(t), np.nan) for _ in range(3))
            for i, k in enumerate(t):
                q = R.get(days[k], {}).get("says", {}).get(n)
                if q and q["mint"] is not None: m[i], b[i], sp[i] = q["mint"], q["base"], q["speaks"]
            y = np.where(np.isfinite(m), np.asarray(X["y"], float), np.nan); ok = np.isfinite(y) & on[t]
            sep = M.separate(X, ok); o = out[a, n] = dict(n_separate=len(sep), value=None, error=None, missing=round(missing, 3))
            if len(sep) >= 20 and np.std((m - b)[ok]) > 0:
                r = M.probability(dict(X, mint=m, base=b, y=y), ok, quick=True)[0]; e = [r["link_error"]] if np.isfinite(r["link_error"]) else []
                o.update(value=round(r["link"], 3), error=round(max(e + [1 / math.sqrt(len(sep))]), 3), skill=round(r["skill"], 4))
            if n != "expected_profit":
                s2 = M.separate(X, np.isfinite(y)); pool.append((m[s2], y[s2])); base.append((b[s2], y[s2]))
            g = ((y - b) ** 2 - (y - m) ** 2)[ok & (sp == 1)]; o.update(spoke=int((sp[ok] == 1).sum()), rows=int(ok.sum()), gain_when_speaking=float(g.mean()) if len(g) else None)
        h = M.honesty(pool); out[a, "calibration"] = dict(n_separate=h["separate"], value=h["value"], honest_limit=h["honest_limit"], baseline=M.honesty(base)["value"], missing=round(missing, 3))
        X = A["magnitude"]; k = [at[d] for d in sorted(R) if np.isfinite(X["y"][at[d]]) and None not in R[d]["says"]["magnitude"]["mint"]]; o = out[a, "magnitude"] = dict(n_separate=len(k) // 5, value=None, error=None, missing=round(missing, 3))
        if len(k) >= 100:
            y = X["y"][k]; m, b = (np.array([R[days[i]]["says"]["magnitude"][z] for i in k], float) for z in ("mint", "base")); d = F.pinball(y, b) - F.pinball(y, m); q = F.pinball(y, b).mean()
            u = d[:len(d) // 5 * 5].reshape(-1, 5).mean(1); e = max(u.std(ddof=1) / math.sqrt(len(u)), M.cluster(d, size=60)[1])      # whichever blocks give the larger error
            o.update(value=round(d.mean() / q, 3), error=round(e / q, 3), inside80=round(float((y <= m[:, 1]).mean()), 3))
        names = ("direction", "risk", "continuation", "false_start", "expected_profit"); speak = [out[a, n] for n in names]
        out[a, "silence"] = dict(n_separate=sum(x["spoke"] for x in speak), value={n: x["gain_when_speaking"] for n, x in zip(names, speak)}, spoke_share=round(sum(x["spoke"] for x in speak) / max(1, sum(x["rows"] for x in speak)), 2))
    return out


def verdict(s, f, z):
    """Words of the test standard for one planned look."""
    if f is None: return "cannot tell"
    if f.get("missing", 0) > .05: return "no verdict: too many days without a forecast"
    if s["id"] == "silence": return "reported only"
    if s["id"] == "calibration": return "cannot tell" if f["value"] is None else "not honest enough" if f["value"] > f["honest_limit"] else "no sign of dishonesty"
    if s["minimum"] is None: return "tracked only, no useful level can be reached"
    if f["value"] is None or f["n_separate"] < (20 if s["id"] in ("continuation", "false_start", "expected_profit") else 30): return "cannot tell"
    v, e = f["value"], f["error"]
    if v - z * e > 0 and (s["score"] == "link" or .75 <= f["inside80"] <= .85): return "passes, waits for a second person's rebuild" + ("" if v >= s["minimum"] else "; real but under the useful level")
    if v + 1.645 * e < s["minimum"]: return "no"
    return "lead" if .5 * math.erfc(-v / e / math.sqrt(2)) >= .8 else "cannot tell"


def news():
    """MINT's live news forecasts, new days only: separate windows, right or wrong against always saying the commoner side."""
    import live
    cfg = live.config()
    if not cfg: return None
    try: return count_news(json.loads(live.raw(live.NEWS)), cfg, live.dt)
    except Exception as e: return dict(error=f"could not be read: {str(e)[:100]}")


def count_news(E, cfg, dt):
    E = E.get("events", E) if isinstance(E, dict) else E; out = {}
    for name in ("Bitcoin", "Gold"):
        free, n, hit, up = "", 0, 0, 0
        for e in sorted((x for x in E if x.get("asset") == name and str(x.get("first_seen", "")) >= cfg["first"]), key=lambda x: x["first_seen"]):
            r, p = (e.get("outcome") or {}).get("result") or {}, e.get("prediction") or {}
            if not r.get("final") or r.get("verdict") not in ("hit", "miss", "partial") or e["first_seen"] < free: continue
            t = dt.datetime.fromisoformat(e["first_seen"].replace("Z", "+00:00")); free = (t + dt.timedelta(hours=float(r.get("window_hours") or 24))).isoformat()
            ok = r["verdict"] != "miss"; n += 1; hit += ok; up += (p.get("direction") == "up") == ok
        out[name] = dict(separate=n, right=hit, best_one_word=max(up, n - up), minimum="100 separate forecasts before any verdict")
    return out


def account(rows):
    out = []
    for k, name in (("frozen", "Best MINT, frozen twin"), ("adaptive", "Adaptive shadow"), ("placebo", "Learner without information"), ("fixed", "Best MINT at the shadow's average size, no learning"), ("cash", "T-bills")):
        e = np.cumprod([1.] + [1 + r[k] for r in rows]); out.append(dict(name=name, start=10000, value_10000=round(10000 * e[-1], 2), return_pct=round(100 * (e[-1] - 1), 3), max_fall_pct=round(100 * float((1 - e / np.maximum.accumulate(e)).max()), 2)))
    return out


def month_end(first, k):
    """First day after k whole months. The first scored day is always the 1st of a month."""
    m = int(first[5:7]) - 1 + k; return f"{int(first[:4]) + m // 12}-{m % 12 + 1:02d}-01"


def shadow(D, inputs, stopped=False):
    """The adaptive shadow over whole months, against its twin at the SAME yearly swing (mixed with T-bills or enlarged), its twin as it is, and both controls."""
    a, f, c = (np.array([r[k] for r in D]) for k in ("adaptive", "frozen", "cash")); k = (a - c).std() / (f - c).std() if (f - c).std() > 0 else 1.
    even = (a - c) - k * (f - c); mon = np.array([r["day"][:7] for r in D]); U = sorted(set(mon)); by = lambda x: 100 * np.array([x[mon == m].sum() for m in U])      # noqa: E731
    x = by(even); acted = sum(r["size"]["adaptive"] != 1 and r["weight"] > 0 for r in inputs); more = {q: 100 * sum(r["adaptive"] - r[q] for r in D) for q in ("frozen", "placebo", "fixed")}
    se = x.std(ddof=1) * math.sqrt(len(x)) if len(x) > 1 else 0.; z = x.sum() / se if se > 0 else 0.; doubled = 100 * sum(abs(r["size"]["adaptive"] - q["size"]["adaptive"]) * r["weight"] * r["unit_cost"] / 2 for r, q in zip(inputs, inputs[1:]) if r["asset"] == q["asset"])
    if stopped: v = "risk failure: the shadow reached its own loss limit"
    elif sum(bool(r["remark"]) for r in D) > .05 * len(D): v = "no verdict: too many days with a remark"
    elif acted < 60: v = "cannot tell: the lessons changed fewer than 60 days"
    elif z >= 2.13 and more["placebo"] > 0 and more["fixed"] > 0 and x.sum() > doubled: v = "passes, waits for a second person's rebuild"
    elif x.sum() + 1.645 * se < .5 * len(U) / 12: v = "no"
    else: v = "lead" if .5 * math.erfc(-z / math.sqrt(2)) >= .8 else "cannot tell"
    return dict(points_at_equal_swing=round(float(x.sum()), 3), error=round(float(se), 3), points_over={q: round(float(w), 3) for q, w in more.items()}, days_changed=acted, verdict=v)


def looks(cfg, P, months=None):
    """Each planned look is worked out once, from whole months, and stored for good."""
    import live
    S = json.load(open(f"{HERE}/standards.json")); D = lines("daily"); have = {r["months"] for r in lines("looks")}
    for k in months or S["looks_months"]:
        end = month_end(cfg["first"], k)
        if k in have or not D or D[-1]["day"] < end or len(P) < 2 or any(d[-1] < end for d, _ in P.values()): continue
        f = forward(P, cfg, end); d = [r for r in D if r["day"] < end]
        live.add("looks", dict(months=k, until=end, shadow=shadow(d, sorted((r for r in lines("inputs") if r["date"] < end), key=lambda r: (r["asset"], r["date"])), live.stopped(d)),
                               prediction={f"{s['asset']}/{s['id']}": dict(verdict=verdict(s, f.get((s["asset"], s["id"])), S["z_per_look"]), found=f.get((s["asset"], s["id"]))) for s in S["rows"]}))


def card(cfg, P=None, T=None):
    S = json.load(open(f"{HERE}/standards.json")); A = json.load(open(f"{HERE}/abilities.json")) if os.path.exists(f"{HERE}/abilities.json") else []
    D = lines("daily"); f = forward(P, cfg) if cfg and P else {}; K = lines("looks"); past = K[-1] if K else None
    months = sum(D[-1]["day"] >= month_end(cfg["first"], k) for k in range(1, 61)) if cfg and D else 0
    rows = []
    for s in S["rows"]:
        x = f.get((s["asset"], s["id"]))
        rows.append(dict(capability=s["capability"], asset=ASSET[s["asset"]], question=s["question"], horizon=s["horizon"], metric=s["minimum_text"], baseline_name=s["baseline"], past=s["past"],
                         forward=(x or dict(value=None, n_separate=0)) | dict(needed=s["years_to_confirm"] and f"about {s['years_to_confirm']:.0f} years at the minimum level", next_look=next((f"after {m} months" for m in S["looks_months"] if m > months), "none left")),
                         minimum=s["minimum"], verdict="not started" if not cfg else past["prediction"][f"{s['asset']}/{s['id']}"]["verdict"] + f" (after {past['months']} months)" if past else "collecting", evidence=s["evidence"], money_value=s["money"]))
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
                learning=dict(lessons=less, health={ASSET[a]: L.word(T[a]["adaptive"]) for a in T} if T else None, accounts=account(D) if D else [], shadow=past["shadow"] | dict(after_months=past["months"]) if past else dict(verdict="collecting", whole_months=months), abilities=A, trades_reviewed=len(faults), mistakes=sum(r["word"] == "mistake" for r in faults)),
                live_news=news() if cfg and P else None, days=len(D), days_with_remark=sum(bool(r["remark"]) for r in D))
