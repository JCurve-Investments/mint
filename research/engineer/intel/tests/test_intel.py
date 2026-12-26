"""Offline property tests of MINT's existing intelligence. Made-up data only.
Run:  python3 -B test_intel.py [folder with a COPY of the live program]      (needs feedparser on PYTHONPATH)
Network is blocked, keys are removed and MINT's data folder is a temporary one: nothing can be sent or written to live data.
Each check returns (holds?, detail). FAULT = the property does not hold. Exit code 0 when the result equals EXPECTED_FAULTS (with --patched the result is only printed)."""
import contextlib, copy, io, json, math, os, random, socket, statistics as st, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
A = [a for a in sys.argv[1:] if not a.startswith("--")]
LIVE = Path(A[0] if A else "/tmp/eng_intel/live").resolve()
if "/home/user/mint" in str(LIVE): sys.exit("run on a copy, not on the repository")
def _no(*a, **k): raise RuntimeError("network blocked by the test")
socket.socket.connect = _no; socket.create_connection = _no; socket.getaddrinfo = _no
for k in ("GROQ_KEY", "TELEGRAM_TOKEN", "TELEGRAM_CHANNEL", "MINT_CLOUD", "CONTACT_EMAIL", "TELEGRAM_OWNER"): os.environ.pop(k, None)
sys.path.insert(0, str(LIVE))
import common, supervisor, forecast, prices, market, decision, library, predict, ai_votes     # noqa: E401
from paper import marketdata, venue, engine, broker, btc_forward, unified_learn as UL, signals as sig, util
TMP = Path(tempfile.mkdtemp(prefix="intel_", dir="/tmp/eng_intel"))
def _folder(test_mode=False): return TMP
for m in (supervisor, forecast, prices, market, decision, library, ai_votes): 
    if hasattr(m, "data_folder"): m.data_folder = _folder
for m in (common, prices, market, library): m.fetch_page = _no
NOW = datetime(2026, 12, 15, 12, tzinfo=timezone.utc); H = timedelta(hours=1); ISO = lambda d: d.isoformat(); MS = lambda d: int(d.timestamp()*1000)
C = []
def check(tag):
    def w(f): C.append((tag, f)); return f
    return w
def path(n, sd=.004, seed=1, p0=60000., end=NOW, bump=None, weekend=1.):
    r = random.Random(seed); p, out = p0, []
    for i in range(n):
        t = end-(n-1-i)*H; k = weekend if t.weekday() >= 5 else 1.
        p *= math.exp(r.gauss(0, sd*k)); out.append([MS(t), p])
    return out
def event(eid="E1", asset="Bitcoin", d="up", seen=NOW, sims=(), prob=.6, mid=1., win=6., thr=1.2, state="context", made=None, **k):
    s = 1 if d == "up" else -1
    return {"id": eid, "asset": asset, "factor": "B1", "title": f"story {eid}", "state": state, "first_seen": ISO(seen), "earliest_report": ISO(seen), "sources": [], "history": [],
            "prediction": {"direction": d, "similar": [{"d1": x, "date": "2026-01-01", "title": "x"} for x in sims], "forecast": {"version": forecast.VERSION, "made": ISO(made or seen), "low": s*mid*.6, "mid": s*mid, "high": s*mid*1.5,
            "window_hours": win, "probability": prob, "threshold": thr, "floor": thr/2, "sigma": 2.}}, "outcome": {}, **k}
def q(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()): return f(*a, **k)

# ------------------------------------------------------------------ volatility
bars = lambda P: [(datetime.fromtimestamp(t/1000, timezone.utc), a, max(a, b), min(a, b), b) for (t, a), (_, b) in zip(P, P[1:])]
@check("V1 paper volatility and trend do not see later prices")
def f():
    P = path(400); now = NOW-100*H
    class V:
        def __init__(s, P): s.P = P
        def order_book(s, x): return {"bids": [(100., 1.)], "asks": [(100.1, 1.)]}
        def ticker(s, x): return {}
        def candles(s, x, r, a, b): return bars(s.P)
    m = {"taker": .0005, "funding_interval_h": 1}
    Q = [[t, p*(3 if t > MS(now) else 1)] for t, p in P]
    a, b = (marketdata.build_snapshot(V(x), "Bitcoin", "S", now, m, now-H)[0] for x in (P, Q))
    return a["sigma_daily_pct"] == b["sigma_daily_pct"] and a["trend_24h_pct"] == b["trend_24h_pct"], "later prices x3: unchanged"
@check("V1 forward momentum uses completed days only")
def f():
    now = NOW; d0 = now.replace(hour=0)
    cs = [{"time": MS(d0-timedelta(days=i)), "close": "100"} for i in range(0, 90)]; cs[0]["close"] = "900"
    class V: get = staticmethod(lambda u: {"candles": cs})
    r = btc_forward.index_daily(V, now, 200); return max(c for _, c in r) == 100 and r[-1][0] < d0, f"last day used {r[-1][0]:%d %b}, today is {now:%d %b}"
@check("V2 annualisation and the hourly-to-daily factor")
def f():
    a = forecast.daily_sigma(path(24*30, .004), "Bitcoin"); b = marketdata.sigma_daily(bars(path(24*30, .004))); w = .4*math.sqrt(24)
    px = [(i, 100*(1.02 if i % 2 else 1.)) for i in range(200)]; v = btc_forward.momentum_weight(px)[1]["vol_annual"]
    return abs(a/w-1) < .08 and abs(b/w-1) < .08 and abs(v/(.0198*math.sqrt(365))-1) < .03, f"daily {a:.2f} and {b:.2f} against {w:.2f}; yearly {v:.3f} against {.0198*math.sqrt(365):.3f} (365 days)"
@check("V3 one x10 price does not move the volatility (forecast.py)")
def f():
    P = path(720); a = forecast.daily_sigma(P, "Bitcoin"); Q = copy.deepcopy(P); Q[400][1] *= 10; keep = prices.download_history; prices.download_history = lambda asset: (Q, "fake")
    try: b = forecast.daily_sigma(prices.get_history("Bitcoin", False, NOW, force=True)["points"], "Bitcoin")
    finally: prices.download_history = keep; [p.unlink() for p in TMP.glob("price_history*")]
    return b/a < 1.5, f"a normal day goes from {a:.1f}% to {b:.1f}% while the bad price stays in the source's 30 days"
@check("V3 one x10 price does not move the volatility (paper engine)")
def f():
    P = path(192); a = marketdata.sigma_daily(bars(P)); Q = copy.deepcopy(P); Q[100][1] *= 10; b = marketdata.sigma_daily(bars(Q)); return b/a < 1.5, f"{a:.1f}% to {b:.1f}% for 8 days"
@check("V3 a zero price does not move the volatility")
def f():
    P = path(720); a = forecast.daily_sigma(P, "Bitcoin"); Q = copy.deepcopy(P); Q[400][1] = 0; b = forecast.daily_sigma(Q, "Bitcoin")
    B = bars(P)[-192:]; Z = list(B); Z[100] = Z[100][:4]+(0.,); return abs(b/a-1) < .02 and abs(marketdata.sigma_daily(Z)/marketdata.sigma_daily(B)-1) < .02, "dropped"
@check("V3 MEMORY REPAIR: volatility returns to its true value once the source corrects the price")
def f():
    P = path(720); a = forecast.daily_sigma(P, "Bitcoin"); Q = copy.deepcopy(P); Q[400][1] *= 10; served = [Q, P]
    keep = prices.download_history; prices.download_history = lambda asset: (served.pop(0), "fake")
    try: r = [forecast.daily_sigma(prices.get_history("Bitcoin", False, NOW+i*H)["points"], "Bitcoin") for i in range(2)]
    finally: prices.download_history = keep; [p.unlink() for p in TMP.glob("price_history*")]
    return r[1] == a, f"{r[0]:.1f}% with the bad price, {r[1]:.1f}% an hour later: the whole history is downloaded again, no volatility is stored"
@check("V3 MEMORY REPAIR: event prices saved in MINT's memory are corrected when the source corrects them")
def f():
    P = path(100); good = copy.deepcopy(P); t = NOW-30*H; i = [x[0] for x in P].index(MS(t+24*H)); P[i][1] *= 10
    ev = event(seen=t, sims=()); mem = {"events": [ev]}; h = lambda X: {"Bitcoin": {"points": X}, "Gold": {"points": X}}
    prices.update_outcomes(mem, h(P), NOW, {}); a = ev["outcome"]["d1"]["move"]; prices.update_outcomes(mem, h(good), NOW+H, {}); b = ev["outcome"]["d1"]["move"]
    true = prices.pct(good[i][1], ev["outcome"]["start_price"]); return abs(b-true) < .1, f"1-day move saved as {a:+.0f}%, stays {b:+.0f}% after the source is right again (true {true:+.1f}%); it then votes as a past event for good"
@check("V3 a zero price at the forecast time does not stop the price step")
def f():
    P = path(100); P[-3][1] = 0.; ev = event(seen=NOW-2*H)
    try: r = forecast.judge(ev, P, NOW); return True, r["verdict"]
    except ZeroDivisionError: return False, "ZeroDivisionError in forecast.path_from: the Price Tracker and Decision agent fail before saving, every run, until the zero is gone"
@check("V3 forward momentum: a false x10 close is refused or flagged")
def f():
    r = random.Random(3); p, X = 100., []
    for i in range(450): p *= math.exp(r.gauss(.002, .025)); X.append(p)
    t = lambda k, bad: btc_forward.momentum_weight([(i, x*(10 if bad and i == 199 else 1)) for i, x in enumerate(X[:200+k])][-200:], False)[1]["scale"]
    n = next(k for k in range(1, 240) if t(k, True) >= .9*t(k, False)); return n < 5, f"scale {t(1, False):.2f} becomes {t(1, True):.2f}; without a correction by the source it is back within 10% after {n} days (recomputed daily, so a correction heals it at once)"
@check("V3 forward momentum: a feed that stopped 5 days ago is refused")
def f():
    d0 = NOW.replace(hour=0); cs = [{"time": MS(d0-timedelta(days=i)), "close": str(100+i % 7)} for i in range(6, 120)]
    class V: get = staticmethod(lambda u: {"candles": cs})
    r = btc_forward.index_daily(V, NOW, 200); w, _ = btc_forward.momentum_weight(r); return w is None, f"last close {r[-1][0]:%d %b}, today {NOW:%d %b}: weight still {w:.2f}; the day is written in the log but not checked"
@check("V4 gold: weekend hours do not dilute a normal weekday")
def f():
    P = path(720, .003, weekend=.3); a = forecast.daily_sigma(P, "Gold"); w = .3*math.sqrt(24); return a/w > .95, f"weekday {w:.2f}%, MINT says {a:.2f}% ({100*(a/w-1):+.0f}%)"

# ------------------------------------------------------------------ ranges and judging
@check("R1 ranges are ordered, one-sided and inside their caps (3,000 made-up events)")
def f():
    r = random.Random(5); bad = 0
    for i in range(3000):
        d = r.choice(["up", "down"]); s = r.choice([.5, 1.3, 4.]); ev = event(d=d, sims=[r.gauss(0, 3) for _ in range(r.randint(0, 6))]); x = forecast.make_forecast(ev, s); g = 1 if d == "up" else -1
        lo, m, hi = g*x["low"], g*x["mid"], g*x["high"]; bad += not (0 <= lo <= m <= hi <= 2*s+.01 and .2 <= x["probability"] <= .9 and 4 <= x["window_hours"] <= 120 and x["threshold"] >= x["floor"])
    return bad == 0, f"{bad} bad of 3000"
@check("R1 the range states its cover (for example 80%) and widens with the horizon")
def f(): x = forecast.make_forecast(event(sims=[1, 2, 3, 4]), 2.); return any("cover" in k or "level" in k for k in x), "one range only (middle half of a few past moves, or fixed multiples); no stated cover, no second level, so it can't be called calibrated"
@check("R2 a finished result is never lost")
def f():
    t = NOW-24*H; P = path(24*30); P = [[a, b*(1.03 if a > MS(t+H) else 1)] for a, b in P]; ev = event(seen=t, sims=[1.]*5); mem = {"events": [ev]}
    forecast.apply(mem, {"Bitcoin": {"points": P}}, {}, NOW); a = ev["outcome"]["result"]["verdict"]; L = path(24*30, end=NOW+30*24*H, seed=2)
    forecast.apply(mem, {"Bitcoin": {"points": L}}, {}, NOW+30*24*H); b = ev["outcome"]["result"]["verdict"]; return a == b, f"'{a}' becomes '{b}' 30 days later, because every result is judged again each run from a 30-day price file"
@check("R2 no result is given when the prices stop inside the window")
def f():
    ev = event(seen=NOW-10*H); r = forecast.judge(ev, path(100, 1e-5, end=NOW-9*H), NOW); return not r.get("final"), f"verdict '{r['verdict']}', final {r['final']}, prices reach {r.get('checked_until')} of 6 hours"
@check("R2 a direction changed later does not change what is judged")
def f():
    t = NOW-3*H; ev = event(d="up", seen=t, sims=[1.]*3, state="watch"); mem = {"events": [ev]}; ev["prediction"]["direction"] = "down"; P = path(100, 1e-5); P = [[a, b*(.95 if a > MS(t) else 1)] for a, b in P]
    forecast.apply(mem, {"Bitcoin": {"points": P}}, {}, NOW); r = ev["outcome"]["result"]["verdict"]; return r != "hit", f"forecast up, turned down after the fall, judged '{r}'; 0 cases in the live record"

# ------------------------------------------------------------------ news
def rss(items):
    p = TMP/"f.xml"; p.write_text('<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>'+"".join(f"<item><title>{t}</title><link>{l}</link>{'<pubDate>'+d+'</pubDate>' if d else ''}<source url=\"https://www.reuters.com\">Reuters</source></item>" for t, l, d in items)+"</channel></rss>", encoding="utf-8"); return str(p)
RF = lambda d: d.strftime("%a, %d %b %Y %H:%M:%S ")
@check("N1 old and undated news is refused")
def f():
    x = rss([("Bitcoin old", "a", RF(NOW-30*H)+"GMT"), ("Bitcoin undated", "b", None), ("Bitcoin new", "c", RF(NOW-2*H)+"GMT")]); k, r = common.search_news("Bitcoin", "x", 24, NOW, x)
    return [s["title"] for s in k] == ["Bitcoin new"], f"kept {[s['title'] for s in k]}, reasons {[s['reason'] for s in r]}"
@check("N1 news dated in the future is refused")
def f(): k, r = common.search_news("Bitcoin", "x", 24, NOW, rss([("Bitcoin future", "a", RF(NOW+48*H)+"GMT")])); return not k, f"kept with age {k[0]['age_hours'] if k else None} hours (the social reader does refuse it); 0 cases in the live record"
@check("N3 time zones are turned into UTC")
def f():
    k, _ = common.search_news("Bitcoin", "x", 24, NOW, rss([("Bitcoin a", "a", RF(NOW-2*H+5.5*H)+"+0530"), ("Bitcoin b", "b", RF(NOW-2*H-5*H)+"EST")])); return [s["age_hours"] for s in k] == [2., 2.], f"ages {[s['age_hours'] for s in k]}"
def story(t, l, org, when): return {"title": t, "link": l, "organisation": org, "source_site": "x.com", "source_name": org, "published": ISO(when), "summary": ""}
def sup(mem_runs):
    [p.unlink() for p in TMP.glob("*.json")]
    for now, ss in mem_runs: q(supervisor.run, [{"scout": "bitcoin", "news": [{"id": "B1", "kept": ss, "error": None}]}], False, now)
    return supervisor.load_memory(False)["events"]
T1 = "SEC sues crypto exchange Kestrel over unregistered securities"
@check("N2 the same story from three sites and three runs is one event")
def f():
    a = [story(T1, "u1", "Reuters", NOW-2*H), story("Crypto exchange Kestrel sued by SEC over unregistered securities", "u2", "CoinDesk", NOW-H), story(T1, "u3", "Bloomberg", NOW-H)]; E = sup([(NOW, a), (NOW+H, a), (NOW+2*H, a)]); return len(E) == 1 and len(E[0]["sources"]) == 3, f"{len(E)} event(s), {[len(e['sources']) for e in E]} sources"
@check("N2 the same link shown again with a newer date is not a new event")
def f(): E = sup([(NOW, [story(T1, "u1", "Reuters", NOW-H)]), (NOW+72*H, [story(T1, "u1", "Reuters", NOW+71*H)])]); return len(E) == 1, f"{len(E)} events for one link; live: 10 of 455 news events are such copies; 39 more began with a new headline under a known link"
@check("N2 past events used as evidence come from before the event, without a copy of itself")
def f():
    e = [{"id": i, "date": d, "asset": "Bitcoin", "factor": "B1", "title": t, "d1": 1.} for i, d, t in (("a", "2026-12-01", "SEC sues crypto lender Osprey over securities"), ("b", "2026-12-15", "SEC sues crypto broker Merlin over securities"), ("c", "2026-12-16", "SEC sues crypto fund Falcon over securities"), ("d", "2026-12-02", T1))]
    r = [x["id"] for x in library.find_similar("Bitcoin", "B1", T1, e, before="2026-12-15")]; return r == ["a"], f"used {r}"
def ai(ans, d="down", sims=()):
    keep = decision.ask_ai
    def g(*a, **k):
        if isinstance(ans, Exception): raise ans
        return copy.deepcopy(ans)
    decision.ask_ai = g; ev = event(d=d, sims=sims, factor_name="x"); ev["prediction"].pop("forecast")
    try: q(decision.analyse_events, {"events": [ev]}, ("groq", "k", "m"), {}, NOW)
    finally: decision.ask_ai = keep
    return ev
@check("N4 a missing or broken AI answer leaves the direction unchanged")
def f():
    r = [ai(x)["prediction"]["direction"] for x in (RuntimeError("timeout"), {}, {"direction": "sideways", "summary": "s"}, {"direction": "up"}, {"direction": None, "summary": "s"})]; return r == ["down"]*5, f"{r}"
@check("N4 the AI cannot overrule three past events that point the other way")
def f(): return ai({"direction": "up", "summary": "s"}, sims=[-1, -2, -1])["prediction"]["direction"] == "down" and ai({"direction": "up", "summary": "s"}, sims=[1, 2, 1])["prediction"]["direction"] == "up", "holds"
@check("N4 the words \"false\" in an AI answer count as false")
def f(): a = decision.check_answer({"is_new_event": "false", "event_date": "unknown", "send_alert": "false", "impact": "low", "alert_title": "t", "alert_message": "m", "reason": "r"}); return not a["send_alert"], f"send_alert stays {a['send_alert']!r}, which the program reads as yes; not seen live"

# ------------------------------------------------------------------ market lenses, warnings, trend
L3 = lambda v: {"lenses": {"Bitcoin": {"volume": {"vote": v, "ratio": 2., "ok": True, "text": "busy"}, "buy_sell": {"vote": v, "ok": True, "text": "buyers"}}}}
@check("C2 'signal check' counts each piece of evidence once")
def f():
    mem = {"events": [], "counter": {}}; market.trigger_events(mem, L3(1), NOW); ev = mem["events"][0]; ev["prediction"]["forecast"] = forecast.make_forecast(ev, 2., L3(1)); s = market.signal_check(mem, L3(1), "Bitcoin", NOW)
    return s["votes"]["news"] == 0, f"no news at all, yet '{s['verdict']}': the event made from volume and buyers/sellers is counted again as news"
@check("W1 old market readings are not used as if they were new")
def f():
    s = {**L3(1), "time": ISO(NOW-48*H)}; ev = event(sims=[1.]); ev["prediction"].pop("forecast"); mem = {"events": [ev]}; forecast.apply(mem, {"Bitcoin": {"points": path(100)}}, s, NOW)
    return "volume" not in ev["prediction"]["forecast"]["lens_scores"], f"readings 48 hours old still give lens scores {ev['prediction']['forecast']['lens_scores']} (happens when a refresh fails and the saved file is used)"
@check("W1 a failed check says Unknown or Watch, never Calm")
def f():
    g = [{"id": "B1", "kept": [], "error": "x"}]; r = lambda n: supervisor.asset_states({"events": []}, [{"scout": "bitcoin", "news": n}, {"scout": "gold", "weekly_news": g+[{"id": "G", "kept": [], "error": None}]}], NOW); a = r(g); return a["Bitcoin"]["state"] == "Unknown" and a["Gold"]["state"] == "Watch", f"all failed: {a['Bitcoin']['state']}, one of two failed: {a['Gold']['state']}"
@check("W1 warnings change no paper trade")
def f():
    cfg = json.load(open(LIVE/"paper/config.json")); s = sig.to_signal(event(state="alerted", seen=NOW), NOW); return sig.eligibility(s, cfg)[0] and "asset_states" not in "".join(p.read_text(encoding="utf-8") for p in (LIVE/"paper").glob("*.py")), "the paper programs never read the Calm / Watch / Alert state"
@check("T1 the 24-hour trend covers 24 hours")
def f():
    P = [[MS(NOW-(60-i)*H), 100.+i] for i in range(61)]; now = NOW+timedelta(minutes=1); p = marketdata.price_at([c for c in bars(P) if c[0]+H <= now], now-24*H); return abs(p-136) < .5, f"price 24 hours back is 136.0, MINT takes {p:.1f}, the close of the hour that was still running (about 23 hours back)"

# ------------------------------------------------------------------ confidence
@check("C1 one more agreeing past event never lowers the likelihood, one against never raises it")
def f():
    p = lambda k, n: forecast.make_forecast(event(sims=[1.]*k+[-1.]*(n-k)), 2.)["probability"]; return all(p(k+1, n+1) >= p(k, n) >= p(k, n+1) for n in range(7) for k in range(n+1)), f"0 of 0: {p(0, 0)}, 3 of 3: {p(3, 3)}, 6 of 6: {p(6, 6)}"
@check("C1 a market lens that agrees never lowers the likelihood")
def f():
    e = event(sims=[1.]*5); a = forecast.make_forecast(e, 2.)["probability"]; b = forecast.make_forecast(e, 2., {"lenses": {"Bitcoin": {"volume": {"vote": 1, "ok": True}}}})["probability"]; return b >= a, f"5 of 5 past events: {a}; and volume agrees: {b} (averaging). 25 of 150 live cases"
@check("C1 a past event against never raises the confidence word")
def f():
    w = lambda *s: decision.confidence({"direction": "up", "similar": [{"d1": x} for x in s]})[0]; a, b = w(1, 1, 1), w(1, 1, 1, -1); return (a, b) not in (("medium", "high"), ("low", "medium")), f"3 of 3 is '{a}', 3 of 4 is '{b}'"

# ------------------------------------------------------------------ learning
def jr(i, t, net, x=0.):
    return {"id": f"r{i}", "asset": "Bitcoin", "direction": "up", "made": ISO(t), "probability": .6, "forecast_pct": 1., "sources": 1, "state": "alerted", "gates": {"relevant": True}, "features": {"news_age_min": 5., "done_before_pct": x, "forecast_vs_noise": 1., "trend_24h_pct": 0., "sigma_daily_pct": 2.}, "trade": {"net_pct": net}}
def learn(f_after, now_days=28.01):
    r = random.Random(2); inc = NOW; J = {"items": {}}
    for i in range(180):
        t = inc-timedelta(days=30)+timedelta(hours=8*i); x = r.gauss(0, 1); y = x+r.gauss(0, .5); J["items"][f"r{i}"] = jr(i, t, f_after(y) if t >= inc+timedelta(days=28) else y, x)
    m0 = {"version": "i", "features": UL.FEATURES, "mu": [0.]*10, "sd": [1.]*10, "weights": [0.]*10, "intercept": 0.}; F = {"initial": "i", "models": {"i": m0}, "approved": [], "auto_adopt": False}; b = copy.deepcopy(F)
    act, c = UL.step(J, F, {}, inc, inc+timedelta(days=now_days)); return act, c, F == b, m0
UL.BOOT = 40
@check("L1 a learned candidate uses no forecast made after its checkpoint")
def f(): a, b = learn(lambda y: y)[1], learn(lambda y: -9*y)[1]; return a["candidates"][0]["model"] == b["candidates"][0]["model"] and a["candidates"][0]["model"]["weights"][1] > 0, "outcomes after the checkpoint changed: same candidate, and it did learn the planted link"
@check("L2 no candidate acts without a person, and the first model stays unchanged")
def f(): act, c, same, m0 = learn(lambda y: y); return act is m0 and same, f"model in use: '{act['version']}', candidate '{c['candidates'][0]['status'][:10]}...'"
@check("L2 the frozen forward test notices a change in its own arithmetic")
def f():
    a = btc_forward.rules_hash(); keep = btc_forward.momentum_weight; btc_forward.momentum_weight = lambda *x: (1., {}); b = btc_forward.rules_hash(); btc_forward.momentum_weight = keep; return a != b, "only the table of numbers is hashed, not the code or paper/config.json (fees, delay, slippage)"

# ------------------------------------------------------------------ paper engine and prices
def kr(bid, ask, n=5, **k): return venue.KrakenFutures(get=lambda u: {"orderBook": {"bids": [[bid-i, 1] for i in range(n)], "asks": [[ask+i, 1] for i in range(n)]}, **k})
def raises(f):
    try: f(); return None
    except Exception as e: return type(e).__name__
@check("P1 an empty, zero, crossed or very wide order book is refused")
def f(): r = [raises(lambda: kr(*x).order_book("S")) for x in ((0, 0, 1), (100, 99), (100, 110), (100, 101, 0))]; return r == ["DataError"]*4, f"{r}"
@check("P1 an order book ten times too high is refused")
def f():
    class V(venue.KrakenFutures):
        def ticker(s, x): return {"mark": 60000., "index": 60000.}
        def order_book(s, x): return {"bids": [(600000., 1.)], "asks": [(600010., 1.)]}
        def candles(s, x, r, a, b): return [c for c in bars(path(400)) if a <= c[0] < b]
    e = raises(lambda: marketdata.build_snapshot(V(), "Bitcoin", "S", NOW, {"taker": .0005, "funding_interval_h": 1}, NOW-H)); return e is not None, "accepted, although the exchange's own mark price (60,000) is in the same snapshot: the account would be valued and traded at 600,005"
@check("P1 an old order book is refused")
def f(): e = raises(lambda: kr(100, 100.1, serverTime=ISO(NOW-3*H)).order_book("S")); return e is not None, "its time stamp is read and never checked (old 1-minute candles are refused)"
@check("P1 one false 1-minute candle does not close a position")
def f():
    pos = {"last_candle": ISO(NOW-5*timedelta(minutes=1)), "side": 1, "stop": 58000., "target": 62000.}; m = [(NOW-timedelta(minutes=3), 60000., 60010., 6000., 60000.)]; r = broker.check_resting_exits(pos, m, NOW, json.load(open(LIVE/"paper/config.json"))); return r is None, f"closed at {r[0]:,.0f} by a low of 6,000: loss is limited to the stop"
@check("P1 a false price leaves no lasting mark on the account")
def f():
    e = engine.Engine.__new__(engine.Engine); e.cfg = {"risk": {"daily_loss_stop": .03}}; pf = {"cash": 10000., "positions": {"Bitcoin": {"side": 1, "entry_price": 60000., "entry_mid": 60000., "qty": .05}}, "peak": 10000., "max_dd": 0., "day_start_equity": 10000., "halted_day": None, "equity_history": []}
    e._mark(pf, {"Bitcoin": 600000.}, NOW); e._mark(pf, {"Bitcoin": 60000.}, NOW+H/12); return pf["max_dd"] < .01, f"account 10,000 again, but worst fall now reads {100*pf['max_dd']:.0f}% for good"

EXPECTED_FAULTS = 24
if __name__ == "__main__":
    n = fa = 0; out = []
    for tag, fn in C:
        try: ok, d = fn()
        except Exception as e: ok, d = None, f"TEST ERROR {type(e).__name__}: {e}"
        n += 1; fa += ok is False; out.append(f"{'ok   ' if ok else 'FAULT' if ok is False else 'ERROR'} | {tag} | {d}")
    print("\n".join(out)); print(f"\n{n} properties, {fa} faults, {sum(x.startswith('ERROR') for x in out)} test errors")
    import shutil; shutil.rmtree(TMP)
    sys.exit(0 if "--patched" in sys.argv or (fa == EXPECTED_FAULTS and not any(x.startswith("ERROR") for x in out)) else 1)
