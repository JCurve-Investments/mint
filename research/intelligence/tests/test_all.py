"""python3 -m pytest -q research/intelligence/tests      (needs the branch claude/project-thread-1hg7pr fetched, for FWD-V1's own code)"""
import datetime as dt, importlib.util, json, math, os, subprocess, sys
import numpy as np, pytest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
import core as C, forecast as F, learner as L, mistakes as X, stream as S, walk as W
UTC = dt.timezone.utc; H6 = dt.timedelta(hours=6)


@pytest.fixture(scope="session")
def V(tmp_path_factory):
    """Best MINT's own live program, unchanged, from its own branch."""
    d = tmp_path_factory.mktemp("fwd") / "v14"; d.mkdir()
    for src, dst in (("v14/live.py", d / "live.py"), ("tracker.py", d.parent / "tracker.py"), ("v14/FWD_V1_PREREG.md", d / "FWD_V1_PREREG.md")):
        r = subprocess.run(["git", "-C", ROOT, "show", f"origin/claude/project-thread-1hg7pr:research/ideal/forward/{src}"], capture_output=True)
        if r.returncode: r = subprocess.run(["git", "-C", ROOT, "show", f"origin/1hg7pr:research/ideal/forward/{src}"], capture_output=True)
        if r.returncode: pytest.skip("FWD-V1's branch is not fetched")
        dst.write_bytes(r.stdout)
    sp = importlib.util.spec_from_file_location("fwdv1", d / "live.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


@pytest.fixture(scope="session")
def past(): return {k: json.load(open(f"{ROOT}/data/{k}_past.json")) for k in ("btc", "gold")}


def test_same_decisions_as_best_mint(V, past):
    d, g = S.btc_books(past["btc"]); p = g[1]; on, _ = C.trend("btc", d, p); held, cost = C.book("btc", p, on, 400)
    eq = pk = 1.; h = 0.
    for i in range(400, 2400):
        if i > 400: eq *= 1 + h * (p[i] / p[i - 1] - 1); pk = max(pk, eq)
        s, v, w, new, c = V.decide("btc", V.NEW, list(p[max(0, i - 700):i + 1]), h, eq, pk); assert s == on[i] and abs(new - held[i]) < 1e-3 and abs(c - cost[i]) < 1e-5; h = new
    gd = sorted(past["gold"]); gp = np.array([past["gold"][k] for k in gd]); on, _ = C.trend("gold", gd, gp)
    for i in range(600, 6200, 7):
        a = max(0, i - 420); cal = V.calendar({dt.date.fromisoformat(gd[k]): gp[k] for k in range(a, i + 1)}); assert V.signal("gold", cal) == on[i], gd[i]


def test_nothing_looks_ahead(past):
    gd = sorted(past["gold"])[-1500:]; p = np.array([past["gold"][k] for k in gd]); q = p.copy(); t = 1200; q[t + 1:] *= 3
    a, b = C.conditions("gold", gd, p), C.conditions("gold", gd, q)
    for k in a: assert (a[k][:t + 1] == b[k][:t + 1]).all()
    A, B = F.all_of("gold", gd, p), F.all_of("gold", gd, q)
    for n in A:
        for who in ("mint", "base"):
            u, v = (np.asarray(Z[n][who])[np.asarray(Z[n]["t"]) <= t] for Z in (A, B)); assert np.array_equal(u, v[:len(u)], equal_nan=True), n
        if n != "magnitude":
            u, v = (F.silence(Z[n])[np.asarray(Z[n]["t"]) <= t] for Z in (A, B)); assert (u == v).all(), n


def test_locked_outcomes_teach_nothing(past):
    gd = sorted(past["gold"])[-1500:]; p = np.array([past["gold"][k] for k in gd]); q = p.copy(); q[901:1301] *= np.exp(np.cumsum(np.random.default_rng(1).normal(0, .03, 400)))
    A, B = F.all_of("gold", gd, p, (900, 1300)), F.all_of("gold", gd, q, (900, 1300))
    for n in A:                                           # other prices in the locked rows: the same knowledge afterwards
        if n in ("magnitude",): continue
        a, b = (np.asarray(Z[n]["ok"]) & np.isfinite(np.asarray(Z[n]["y"], float)) for Z in (A, B)); ta, tb = (np.asarray(Z[n]["t"]) for Z in (A, B)); assert not ((ta[a] > 894) & (ta[a] < 1300)).any() and sorted(ta[a][ta[a] < 890]) == sorted(tb[b][tb[b] < 890])
    x, y = F.direction("gold", gd, p, (900, 1300)), F.direction("gold", gd, q, (900, 1300)); assert x["seen"][1290] == x["seen"][910] and x["base"][1290] == y["base"][1290] and (F.silence(x)[1000:1290] == F.silence(y)[1000:1290]).all()


def test_learner_uses_only_finished_rows():
    R = S.past(f"{ROOT}/data/btc_past.json", f"{ROOT}/data/gold_past.json")["gold"]; Q = [dict(r) for r in R]
    for r in Q[3000:]: r["gain"] *= -5
    x, y = W.walk(R, 252)[1], W.walk(Q, 252)[1]; assert (x[:3002] == y[:3002]).all()


def test_planted_mistakes_are_found_and_losses_are_not_blamed(V):
    rng = np.random.default_rng(5); good = bad = found = blamed = 0
    for k in range(300):
        n = 260; r = rng.standard_normal(n) * .03; r[210:240] += .01; r[240:] -= .02; p = 1000 * np.cumprod(1 + r); rows = []; h = 0.; eq = pk = 1.
        for i in range(200, n):
            if i > 200: eq *= 1 + h * (p[i] / p[i - 1] - 1); pk = max(pk, eq)
            s, v, w, new, c = V.decide("btc", V.NEW, list(p[:i + 1]), h, eq, pk); t = dt.datetime(2027, 1, 1, tzinfo=UTC) + dt.timedelta(days=i)
            rows.append(dict(decision_utc=V.stamp(t), logged_utc=V.stamp(t + dt.timedelta(minutes=5)), book="btc 00", signal=int(s), price=p[i], volatility=v, book_equity=eq, book_peak=pk, target_weight=w, held_weight=new, cost_modelled=c, cost_actual=c, reason="x")); h = new
        own = {x["decision_utc"]: (x["price"], x["signal"]) for x in rows}
        T = X.trades(rows, own); good += len(T); blamed += sum(t["word"] == "mistake" for t in T)
        live = [i for i, x in enumerate(rows) if x["held_weight"] > 0 and i + 2 < len(rows)]
        if not live: continue
        i = int(rng.choice(live)); Z = [dict(x) for x in rows]; what = k % 6
        if what == 0: Z[i]["held_weight"] *= .7
        if what == 1: Z[i]["price"] *= 1.02
        if what == 2: Z[i]["logged_utc"] = V.stamp(X.when(Z[i]["decision_utc"]) + dt.timedelta(minutes=90))
        if what == 3: Z.pop(i + 1)
        if what == 4: i = next(j for j in range(len(Z)) if Z[j]["cost_modelled"] > 0); Z[i]["cost_actual"] = 3 * Z[i]["cost_modelled"] + .001
        if what == 5: Z[i]["signal"] = 1 - Z[i]["signal"]
        bad += 1; found += any(t["word"] == "mistake" for t in X.trades(Z, own)) or (what in (0, 1, 2, 5) and any(X.decision_faults(Z[j], Z[j - 1] if j else None, *own.get(Z[j]["decision_utc"], (None, None))) for j in range(len(Z))))
    print(dict(trades=good, blamed=blamed, planted=bad, found=found)); assert good > 300 and blamed == 0 and found >= .95 * bad


def test_verdicts():
    import score
    rng = np.random.default_rng(2); D = [dict(day=str(dt.date(2027, 1, 1) + dt.timedelta(days=i)), frozen=x, adaptive=x, placebo=x, fixed=x, cash=1e-4, remark="") for i, x in enumerate(rng.normal(.0005, .01, 365))]
    I = [dict(asset="btc", size=dict(adaptive=.5), weight=.5, unit_cost=.001) for _ in D]
    assert score.shadow(D, [r | dict(size=dict(adaptive=1.)) for r in I])["verdict"].startswith("cannot tell")
    assert score.shadow([r | dict(adaptive=r["frozen"] + 5e-4 + .001 * rng.standard_normal()) for r in D], I)["verdict"].startswith("passes")
    assert score.shadow([r | dict(adaptive=r["frozen"] - 5e-4) for r in D], I)["verdict"] == "no"
    assert score.shadow([r | dict(adaptive=.5 * r["frozen"] + .5e-4) for r in D], I)["points_at_equal_swing"] == pytest.approx(0, abs=1e-6)      # merely holding half is no gain
    assert score.month_end("2027-01-01", 12) == "2028-01-01" and score.month_end("2027-03-01", 24) == "2029-03-01"
    s = dict(id="risk", minimum=.24, score="link"); f = lambda v, e, n=60: dict(value=v, error=e, n_separate=n, missing=0.)      # noqa: E731
    assert [score.verdict(s, x, 2.9).split(",")[0] for x in (f(.5, .1), f(.05, .1), f(.2, .1), f(.05, .2), f(.5, .1, 10))] == ["passes", "no", "lead", "cannot tell", "cannot tell"]


def test_the_twin_moves_once(monkeypatch):
    sys.modules.pop("live", None); import live
    day = lambda n: str(dt.date(2027, 3, 1) + dt.timedelta(days=n)); log = lambda a, b: dict(decisions=[], daily=[dict(day=day(i), candidate="0", cash="0", void="", note="") for i in range(a, b)], btc={}, gold={})      # noqa: E731
    now = lambda n: dt.datetime(2027, 3, 1, 7, tzinfo=UTC) + dt.timedelta(days=n); own = []; monkeypatch.setattr(live, "rows_of", lambda n: own)      # noqa: E731
    def gone(k):
        if k == 0: raise RuntimeError("404")
        return log(0, 40)
    both = lambda k: log(0, 10) if k == 0 else log(0, 40)      # noqa: E731
    assert live.best_mint(now(12), both)["changed"] is None and live.best_mint(now(20), both)["changed"] == day(9)
    own = [dict(day=day(9), remark="")]
    with pytest.raises(RuntimeError): live.best_mint(now(12), gone)
    assert live.best_mint(now(20), gone)["changed"] == day(9)
    own = [dict(day=day(10), remark=live.MOVED)]; b = live.best_mint(now(30), lambda k: log(0, 30) if k == 0 else log(0, 40)); assert b["changed"] == day(9) and b["daily"][-1]["day"] == day(39)      # FWD-V1 came back: no return
    bad = [dict(adaptive=-.003, frozen=0.)] * 10; assert live.stopped(bad) and not live.stopped(bad[:3])
    sys.modules.pop("live", None)


def fake_market(V, days=150, seed=3):
    """Best MINT's log for `days` made-up days after today's real prices would end, written by its own decide() and result()."""
    rng = np.random.default_rng(seed); past = json.load(open(f"{ROOT}/data/btc_past.json")); g0 = json.load(open(f"{ROOT}/data/gold_past.json"))
    first = dt.datetime(2027, 1, 1, tzinfo=UTC); t = dt.datetime(2025, 6, 28, tzinfo=UTC); px = past["2025-06-28T00:00:00Z"]; bars = {}
    while t <= first + dt.timedelta(days=days): bars[t] = px; px *= math.exp(.001 + .015 * rng.standard_normal()); t += H6
    d = dt.date(2025, 7, 1); gp = g0["2025-06-30"]; gold = {dt.date.fromisoformat(k): v for k, v in g0.items() if k > "2025-01-01"}
    while d <= first.date() + dt.timedelta(days=days):
        if d.weekday() < 5 and (d.month, d.day) not in ((1, 1), (12, 25), (7, 4)): gp *= math.exp(.0008 + .009 * rng.standard_normal()); gold[d] = gp
        d += dt.timedelta(days=1)
    R, D = [], []; s = first - dt.timedelta(days=5); state = {}; booked = str((s - dt.timedelta(days=1)).date())
    while s < first + dt.timedelta(days=days):
        b = f"btc {s:%H}"; p = [bars[k] for k in sorted(bars) if k <= s and k.hour == s.hour]; o = state.get(b); h = float(o["held_weight"]) if o else 0.; eq = float(o["book_equity"]) * (1 + h * (p[-1] / float(o["price"]) - 1)) if o else 1.; pk = max(float(o["book_peak"]), eq) if o else 1.
        on, v, w, new, c = V.decide("btc", V.NEW, p, h, eq, pk); r = dict(model=V.NEW, book=b, decision_utc=V.stamp(s), logged_utc=V.stamp(s + dt.timedelta(minutes=5)), signal=int(on), price=p[-1], volatility=v, held_weight=new, book_equity=eq, book_peak=pk, cost_modelled=c, cost_actual=c * 1.1, action="buy" if new > h else "sell" if new < h else "none", reason="x", note="")
        R.append(r); state[b] = r
        if s.hour == 6:
            days_ = [k for k in sorted(gold) if k < s.date()]; q = [gold[k] for k in days_]; o = state.get("gold"); h = float(o["held_weight"]) if o else 0.; fresh = not o or o["note"] < str(days_[-1])
            on, v, w, new, c = V.decide("gold", V.NEW, q, h, 1., 1., V.calendar({k: gold[k] for k in days_[-420:]}))
            if not fresh: new, c = h, 0.
            r = dict(model=V.NEW, book="gold", decision_utc=V.stamp(s), logged_utc=V.stamp(s + dt.timedelta(minutes=5)), signal=int(on), price=q[-1], volatility=v, held_weight=new, book_equity=1., book_peak=1., cost_modelled=c, cost_actual=c, action="none", reason="x" if fresh else "no new session", note=str(days_[-1])); R.append(r); state["gold"] = r
        s += H6
    start = first - dt.timedelta(days=5)
    for k in range(days + 5 - 1):
        day = (start + dt.timedelta(days=k)).date(); f, bill = 1e-4 * rng.standard_normal(), .036 / 365; cl = {a: v for a, v in gold.items() if a <= day}
        now = [r for r in R if X.when(r["decision_utc"]) < dt.datetime.combine(day, dt.time(), UTC) + dt.timedelta(days=1)]
        z = V.result(day, bars, cl, f, bill, now, start, booked); booked = max(booked, str(max(cl))); D.append(dict(day=str(day), candidate=z["candidate"], cash=bill, void="", note=f"gold to {booked}; funding {f * 1e4:.2f} bp from 24 hours"))
    return bars, gold, R, D, first


def test_a_late_gold_close_loses_no_cost(monkeypatch):
    """A close that reaches the twin's log only after the next one was booked: every trade is still charged exactly once."""
    sys.modules.pop("live", None); import live
    S = ["2027-03-01", "2027-03-02", "2027-03-03", "2027-03-04", "2027-03-05", "2027-03-08", "2027-03-09"]; late = "2027-03-04"
    R = [dict(book="gold", note=S[i], decision_utc=S[i + 1] + "T06:00:00Z", held_weight=str(.1 * i), cost_actual=str(10. ** -i)) for i in range(5)]
    def total(hide):
        paid, seen = 0., None
        for i in range(2, 7):
            if S[i] == hide: continue                     # not known when its turn came
            gold = {d: 100. for d in S if d != hide or i > 4}; days = sorted(d for d in gold if d <= S[i]); g, _, seen = live.frozen_gold(dict(gold=gold, decisions=R), days[-2], days[-1], seen); paid -= g
        return paid
    assert abs(total(None) - 1.1111) < 1e-9 and abs(total(late) - 1.1111) < 1e-9
    sys.modules.pop("live", None)


def test_pre_launch_period(V, tmp_path, monkeypatch):
    """Starts at 18:00, equals Best MINT until midnight, stops by itself, and its accounts by asset add up to the whole."""
    monkeypatch.setenv("INTEL_LIVE", str(tmp_path / "early")); sys.modules.pop("live", None); import live
    bars, gold, R, D, first = fake_market(V, 20, 5); cfg = dict(first="2027-01-02", last="2027-01-07", start="2027-01-01T18:00:00Z", rules="x"); os.makedirs(live.LIVE); json.dump(cfg, open(f"{live.LIVE}/config.json", "w"))
    seed, copy = live.seeds(None), L.copy_of; seed["btc"]["adaptive"].update(active="always/less", size=.5, trials=1); seed["btc"]["adaptive"]["lessons"]["always/less"].update(state="on trial", nth=1)
    monkeypatch.setattr(live, "seeds", lambda x: copy(seed)); monkeypatch.setattr(live, "fingerprint", lambda: "x"); monkeypatch.setattr(live, "write_forecasts", lambda *a: None)
    monkeypatch.setattr(live, "btc_new", lambda n: {V.stamp(t): v for t, v in bars.items() if t <= n}); monkeypatch.setattr(live, "gold_new", lambda n: {str(d): v for d, v in gold.items() if d < n.date() and str(d) > "2025-06-30"})
    log = lambda n: dict(changed=None, decisions=[r for r in R if X.when(r["decision_utc"]) <= n], daily=[r for r in D if r["day"] < str(n.date())], btc={V.stamp(t): v for t, v in bars.items() if t <= n and t >= first - dt.timedelta(days=9)}, gold={str(d): v for d, v in gold.items() if d < n.date() and d >= first.date() - dt.timedelta(days=12)})      # noqa: E731
    monkeypatch.setattr(live, "best_mint", log)
    for k in range(12): live.run(first + dt.timedelta(days=k, hours=6 if k else 12))
    Q = live.rows_of("daily"); assert [r["day"] for r in Q] == [f"2027-01-{i:02d}" for i in range(2, 8)] and not live.broken() and not [r for r in Q if r["remark"]], Q
    for r in Q:
        for k in ("frozen", "adaptive"): assert abs((r["part"]["btc"][k] + r["part"]["gold"][k]) / 2 - r[k]) < 1e-12
    assert any(r["adaptive"] != r["frozen"] for r in Q) and not [r for r in live.rows_of("sizes") if r["for"] > "2027-01-07"]
    J = json.load(open(f"{live.LIVE}/runs.json")); assert J["status"] == "finished" and J["combined"]["series"][0][0] == "2027-01-01" and len(J["gold"]["series"]) == 7; print(J["combined"], J["remarks"])
    p = f"{live.LIVE}/opening.jsonl"; B = log(first + dt.timedelta(days=9)); day = "2027-01-02"; os.remove(p); live.opening(dict(start=day + "T00:00:00Z"), B); o = live.rows_of("opening")[0]
    assert abs(o["combined"] - next(r["candidate"] for r in D if r["day"] == day)) < 3e-6      # over a whole weekend day it is Best MINT's own day
    sys.modules.pop("live", None)


def test_rehearsal(V, tmp_path, monkeypatch):
    """The whole daily program over made-up days: accounts meet Best MINT's own, sizes are logged first, records are chained, only live/ is written."""
    monkeypatch.setenv("INTEL_LIVE", str(tmp_path / "live")); sys.modules.pop("live", None)
    import live, score
    bars, gold, R, D, first = fake_market(V); before = {f: os.stat(f"{ROOT}/{f}").st_mtime for f in os.listdir(ROOT) if f.endswith((".py", ".md", ".json"))}
    os.makedirs(live.LIVE); json.dump(dict(first=str(first.date()), rules="x"), open(f"{live.LIVE}/config.json", "w")); monkeypatch.setattr(live, "fingerprint", lambda: "x"); monkeypatch.setattr(live, "raw", lambda *a, **k: b"[]")
    seed, copy = live.seeds(None), L.copy_of
    seed["btc"]["adaptive"].update(active="weak/less", size=.75, trials=1); seed["btc"]["adaptive"]["lessons"]["weak/less"].update(state="on trial", nth=1)      # so that the shadow really differs
    monkeypatch.setattr(live, "seeds", lambda x: copy(seed)); full = live.card; import measure as M_
    monkeypatch.setattr(live, "card", lambda P, T: full(P, T) if len(live.rows_of("daily")) % 50 == 48 else None)      # the scorecard is slow; three times is enough
    say = live.write_forecasts; monkeypatch.setattr(live, "write_forecasts", lambda c, n, P: say(c, n, P) if n.day % 5 == 0 else None)      # the slowest step
    skip = {40, 41}
    for k in range(-1, 149):
        now = first + dt.timedelta(days=k, hours=6, minutes=45)
        if k in skip: continue
        monkeypatch.setattr(live, "btc_new", lambda n: {live.C and f"{t:%Y-%m-%dT%H:%M:%SZ}": v for t, v in bars.items() if t <= n}); monkeypatch.setattr(live, "gold_new", lambda n: {str(d): v for d, v in gold.items() if d < n.date() and str(d) > "2025-06-30"})
        dec = [r for r in R if X.when(r["decision_utc"]) <= now]; day = [r for r in D if r["day"] < str(now.date())]
        monkeypatch.setattr(live, "best_mint", lambda n: dict(changed=None, decisions=dec, daily=day, btc={V.stamp(t): v for t, v in bars.items() if t <= now and t >= first - dt.timedelta(days=9)}, gold={str(d): v for d, v in gold.items() if d < now.date() and d >= first.date() - dt.timedelta(days=12)}))
        live.run(now)
    full(live.series(now, live.btc_new(now), live.gold_new(now)), live.taught(None))
    Q = live.rows_of("daily"); assert len(Q) == 148 and not live.broken()
    assert not [r for r in Q if "recount" in r["remark"]], [r for r in Q if r["remark"]][:3]
    late = [r["day"] for r in Q if "no size" in r["remark"]]; print("days without a size", late, "lessons", len(live.rows_of("lessons")), json.load(open(f"{live.LIVE}/scorecard.json"))["learning"]["accounts"]); assert 1 <= len(late) <= 5
    assert any(r["weight"] > 0 for r in live.rows_of("inputs") if r["asset"] == "gold") and any(r["weight"] > 0 for r in live.rows_of("inputs") if r["asset"] == "btc")
    for r in live.rows_of("sizes"): assert r["logged"] < r["must_be_before"] and r["newest_close"] < r["for"]
    for r in live.rows_of("inputs"): assert r["size"]["adaptive"] <= 1.15 and r["size"]["adaptive"] >= .5
    T = [r["word"] for r in live.rows_of("faults")]; print("trades", len(T), {w: T.count(w) for w in set(T)}); assert "mistake" not in T
    assert before == {f: os.stat(f"{ROOT}/{f}").st_mtime for f in before}
    b = [r for r in live.rows_of("inputs") if r["asset"] == "btc"]; m0, w0 = 1., b[0]["weight"]; acted = 0
    for r in b:                                           # a second way: value the shadow's own book, m x weight, from scratch
        m, w = r["size"]["adaptive"], r["weight"]; own = r["gain"] * (m if w > 0 else m0) - (m - 1) * w * r["finance"] - (abs(m - m0) * w * r["unit_cost"] if w > 0 and w0 > 0 else 0)
        assert abs(own - r["gain"] - r["gap"]["adaptive"]) < 1e-12; acted += m != 1 and w > 0; m0, w0 = m, w
    print("days the shadow differed", acted); assert acted > 5
    for _ in range(2): score.looks(dict(first="2027-01-01"), live.series(now, live.btc_new(now), live.gold_new(now)), [3])          # a look is worked out once
    K = live.rows_of("looks"); assert len(K) == 1 and K[0]["until"] == "2027-04-01" and "too many days without" in K[0]["prediction"]["btc/direction"]["verdict"]; print(K[0]["shadow"])
    def dead(n): raise RuntimeError("down")
    now += dt.timedelta(days=1); monkeypatch.setattr(live, "gold_new", dead); monkeypatch.setattr(live, "btc_new", lambda n: {f"{t:%Y-%m-%dT%H:%M:%SZ}": v for t, v in bars.items() if t <= n})
    n = len(live.rows_of("sizes")); live.run(now); new = live.rows_of("sizes")[n:]; assert [r["asset"] for r in new] == ["btc"]      # gold's source is down: Bitcoin goes on
    p = f"{live.LIVE}/sizes.jsonl"; s = open(p).read(); open(p, "w").write(s.replace('"adaptive": 1.0', '"adaptive": 1.1', 1)); assert live.broken(); monkeypatch.setattr(live, "best_mint", lambda n: 1 / 0)
    with pytest.raises(SystemExit): live.run(now)
    sys.modules.pop("live", None)
