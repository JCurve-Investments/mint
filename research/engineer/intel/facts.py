"""Counts from MINT's recorded live forecasts (copy of origin/main in scratch). Counts only: no profit, no frozen-test ledger."""
import json, sys, math, statistics as st, collections
from datetime import datetime, timedelta, timezone
R = sys.argv[1] if len(sys.argv) > 1 else "/tmp/eng_intel/live"
T = lambda s: datetime.fromisoformat(s)
J = lambda p: json.load(open(f"{R}/{p}", encoding="utf-8"))
def wil(k, n, z=1.96):
    if not n: return None
    p = k/n; d = 1+z*z/n; c = (p+z*z/2/n)/d; h = z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d
    return f"{k}/{n} = {100*p:.0f}% ({100*(c-h):.0f} to {100*(c+h):.0f})"
def thin(ev):
    """non-overlapping: the next forecast of an asset counts only after the window of the last counted one has ended"""
    out, free = [], {}
    for e in sorted(ev, key=lambda e: e["first_seen"]):
        t = T(e["first_seen"]); f = e["prediction"]["forecast"]
        if t >= free.get(e["asset"], t):
            out.append(e); free[e["asset"]] = t+timedelta(hours=f["window_hours"])
    return out
E = J("data/seen_events.json")["events"]
F = [e for e in E if (e.get("prediction") or {}).get("forecast")]
fc = lambda e: e["prediction"]["forecast"]
v = lambda e: ((e.get("outcome") or {}).get("result") or {}).get("verdict")
fin = [e for e in F if ((e.get("outcome") or {}).get("result") or {}).get("final") and v(e) in ("hit", "miss", "partial", "no_clear_move")]
print("events", len(E), "with forecast", len(F), "final", len(fin), "first", min(e["first_seen"] for e in E)[:16], "last", max(e["first_seen"] for e in E)[:16])
print("market-triggered", sum(bool(e.get("market_triggered")) for e in F))
note = [e for e in fin if fc(e).get("note")]
lag = lambda e: (T(fc(e)["made"])-T(e["first_seen"])).total_seconds()/3600
print("final with note 'made after the event':", len(note), "| lag hours median/max", round(st.median(map(lag, note)), 1) if note else None, round(max(map(lag, note)), 1) if note else None)
mm = [e for e in F if (fc(e)["mid"] > 0) != (e["prediction"]["direction"] == "up")]
print("direction no longer matches the forecast (changed after the forecast):", len(mm), "of which final", sum(e in fin for e in mm), "without note", sum(1 for e in mm if not fc(e).get("note")))
live = [e for e in fin if not fc(e).get("note") and e not in mm]
for name, s in (("ALL final (what the accuracy page counts)", fin), ("notes only", note), ("LIVE only", live), ("LIVE thinned", thin(live))):
    c = collections.Counter(map(v, s)); d = c["hit"]+c["miss"]+c["partial"]
    print(f"\n{name}: n {len(s)} {dict(c)} hit+partial {wil(c['hit']+c['partial'], d)} | hit/(hit+miss) {wil(c['hit'], c['hit']+c['miss'])}")
    up = [e for e in s if v(e) in ("hit", "miss")]
    print("   share 'down'", wil(sum(e['prediction']['direction'] == 'down' for e in up), len(up)), " always-down", wil(sum((v(e) == 'hit') == (e['prediction']['direction'] == 'down') for e in up), len(up)))
    for a, b in ((0, .5), (.5, .6), (.6, .7), (.7, 1.01)):
        x = [e for e in s if a <= fc(e)["probability"] < b and v(e) in ("hit", "miss", "partial")]
        if x: print(f"   said {a:.2f}-{b:.2f}: mean said {st.mean(fc(e)['probability'] for e in x):.2f}, came {wil(sum(v(e) in ('hit', 'partial') for e in x), len(x))}; strict hit {wil(sum(v(e) == 'hit' for e in x), len(x))}")
print("\nBY ASSET, live thinned"); 
for a in ("Bitcoin", "Gold"):
    x = [e for e in thin(live) if e["asset"] == a and v(e) in ("hit", "miss", "partial")]; print("  ", a, wil(sum(v(e) != "miss" for e in x), len(x)))
print("\nRANGE (size of the move, for hit and partial only)")
for name, s in (("live", live), ("live thinned", thin(live))):
    x = [e for e in s if e["outcome"]["result"].get("size")]; c = collections.Counter(e["outcome"]["result"]["size"] for e in x); print("  ", name, dict(c), "inside:", wil(c["inside the predicted range"], len(x)))
print("SIGMA: share of 24 h moves (from the first report) within 1 and 2 of the forecast's normal day")
for a in ("Bitcoin", "Gold"):
    x, free = [], None
    for e in sorted((e for e in live if e["asset"] == a), key=lambda e: e["earliest_report"]):
        d = ((e.get("outcome") or {}).get("d1") or {}).get("move"); t = T(e["earliest_report"])
        if d is None or (free and t < free): continue
        x.append(abs(d)/fc(e)["sigma"]); free = t+timedelta(hours=24)
    if x: print("  ", a, "n", len(x), "within 1:", wil(sum(i <= 1 for i in x), len(x)), "(68 wanted) within 2:", wil(sum(i <= 2 for i in x), len(x)), "(95 wanted)")
print("\nCONFIDENCE WORD, live"); 
for w in ("high", "medium", "low"):
    x = [e for e in live if (e.get("analysis") or {}).get("confidence") == w and v(e) in ("hit", "miss", "partial")]; y = [e for e in thin(live) if e in x]
    print("  ", w, wil(sum(v(e) != "miss" for e in x), len(x)), "| thinned", wil(sum(v(e) != "miss" for e in y), len(y)))
print("\nEVIDENCE: distinct dates among the similar events"); s = [e["prediction"].get("similar") or [] for e in F]; s = [x for x in s if len(x) >= 2]
print("   forecasts with 2+ similar", len(s), "mean similar", round(st.mean(map(len, s)), 2), "mean distinct dates", round(st.mean(len({y['date'] for y in x}) for x in s), 2), "with neighbours within 1 day", sum(any(abs((T(a['date'])-T(b['date'])).days) <= 1 for i, a in enumerate(x) for b in x[:i]) for x in s))
fut = [e for e in E if T(e["earliest_report"]) > T(e["first_seen"])+timedelta(minutes=5)]; print("future-dated reports", len(fut))
pub = [x for e in E for x in e["sources"] if not x.get("published")]; print("sources without date", len(pub))
z = [(e["id"], k) for e in E for k, x in (e.get("outcome") or {}).items() if isinstance(x, dict) and "price" in x and (not x["price"] or x.get("move") is None or abs(x["move"]) > 25)]; print("stored bad price checks", z[:5], len(z))
ti = collections.Counter((e["asset"], e["title"].lower()) for e in E); print("same title kept as two events", sum(n > 1 for n in ti.values()))
print("\nREADER FAILURES: ai errors in runs"); 
import glob
rows = [json.loads(l) for f in glob.glob(f"{R}/data/ai_votes/*.jsonl") for l in open(f, encoding="utf-8")]; print("  ", len(rows), collections.Counter((r["step"], r["handling"]) for r in rows), "errors", collections.Counter((r["error"] or "")[:60] for r in rows if r["error"]).most_common(3))
print("\nRUNS"); L = J("data/run_log.json"); t = [T(x["start"]) for x in L]; g = [(b-a).total_seconds()/60 for a, b in zip(t, t[1:])]
print("  ", len(L), "runs", t[0], t[-1], "gap median", round(st.median(g), 1), "p95", round(sorted(g)[int(.95*len(g))]), "max", round(max(g)), "failed", sum(not x["ok"] for x in L))
g = g[-1000:]; print("   last 1000 gaps median", round(st.median(g), 1), "p95", round(sorted(g)[950]), "max", round(max(g)))
M = J("data/market.json"); now = T(M["time"]); b = M["Bitcoin"]
print("\nMARKET STATE", M["time"], "errors", M["errors"]); k = sorted(map(int, b["flow"])); print("   newest flow hour", datetime.fromtimestamp(k[-1], timezone.utc), "cursor", datetime.fromtimestamp(int(b["trades_cursor"])/1e9, timezone.utc), "buckets in 24h", sum(i > now.timestamp()-86400 for i in k), "of", len(k))
print("   ", json.dumps(M["lenses"], indent=0)[:1500])
for a in ("bitcoin", "gold"):
    P = J(f"data/price_history_{a}.json"); p = P["points"]; print("   history", a, P["source"], P["downloaded"][:16], len(p), datetime.fromtimestamp(p[-1][0]/1000, timezone.utc))
    r = [(math.log(y[1]/x[1]), datetime.fromtimestamp(y[0]/1000, timezone.utc)) for x, y in zip(p, p[1:])]
    we = lambda d: d.weekday() == 5 or (d.weekday() == 6 and d.hour < 23) or (d.weekday() == 4 and d.hour >= 22)
    sd = lambda q: 100*math.sqrt(24)*st.pstdev(q); print("      sigma all", round(sd([i for i, _ in r]), 2), "open hours", round(sd([i for i, d in r if not we(d)]), 2), "weekend", round(sd([i for i, d in r if we(d)]), 2))
# ---- the gate journal keeps every forecast: direction and width counts only (no profit field is read)
print("\nGATE JOURNAL (all forecasts, counts only)")
G = [r for r in J("paper/validation/gates/opportunities.json")["items"].values() if r.get("trade")]
def gthin(rows):
    out, free = [], {}
    for r in sorted(rows, key=lambda r: r["made"]):
        t = T(r["made"])
        if t >= free.get(r["asset"], t): out.append(r); free[r["asset"]] = t+timedelta(hours=r["window_h"])
    return out
mv = lambda r: r["trade"]["move_to_window_end_pct"]
for name, s in (("all", G), ("thinned", gthin(G))):
    x = [r for r in s if mv(r)]
    print(f"  {name}: n {len(x)}, direction right at the end of the window {wil(sum(mv(r) > 0 for r in x), len(x))}, says down {wil(sum(r['direction'] == 'down' for r in x), len(x))}, always-down right {wil(sum((mv(r) > 0) == (r['direction'] == 'down') for r in x), len(x))}")
    for a, b in ((0, .5), (.5, .6), (.6, .7), (.7, 1.01)):
        y = [r for r in x if a <= r["probability"] < b]
        if y: print(f"     said {a:.2f}-{b:.2f}: mean {st.mean(r['probability'] for r in y):.2f}, right {wil(sum(mv(r) > 0 for r in y), len(y))}")
    for a in ("Bitcoin", "Gold"):
        y = [r for r in x if r["asset"] == a and r["features"].get("sigma_window_pct")]; z = [abs(mv(r))/r["features"]["sigma_window_pct"] for r in y]
        print(f"     width {a}: within 1 swing {wil(sum(i <= 1 for i in z), len(z))} (68 wanted), within 2 {wil(sum(i <= 2 for i in z), len(z))} (95 wanted)")
old = [e for e in F if v(e) == "no_price"]
print("\nFORGOTTEN RESULTS: forecasts now shown as 'no price'", len(old), "first seen", min(e["first_seen"] for e in old)[:16], "to", max(e["first_seen"] for e in old)[:16], "| oldest one still judged", min(e["first_seen"] for e in fin)[:16], "| of the forgotten, gate journal still has", sum(e["id"] in J("paper/validation/gates/opportunities.json")["items"] for e in old))
# ---- does one article start two events?
seen, b = {}, []
for e in sorted(E, key=lambda e: e["first_seen"]):
    if not e["sources"]: continue
    f = min(e["sources"], key=lambda s: s["found_at"])
    if f["link"] and f["link"] in seen: b.append((e, seen[f["link"]], f))
    for s in e["sources"]: seen.setdefault(s["link"], s)
print("\nKNOWN LINK STARTS A NEW EVENT:", len(b), "of", sum(bool(e["sources"]) for e in E), "news events; same headline too:", sum(x[1]["title"].lower() == x[2]["title"].lower() for x in b), "; states", dict(collections.Counter(x[0]["state"] for x in b)))
