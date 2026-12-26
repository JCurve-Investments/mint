"""Tests of mix.py with made-up sources (no web). usage: python3 -B test_mix.py"""
import csv, importlib.util, json, math, os, random, shutil, sys, tempfile, io, contextlib
sys.dont_write_bytecode = True; from datetime import date, datetime, timedelta, timezone
H = os.path.dirname(os.path.abspath(__file__)); S = importlib.util.spec_from_file_location("mix", H + "/mix.py"); M = importlib.util.module_from_spec(S); S.loader.exec_module(M); T = tempfile.mkdtemp(prefix="mixtest"); n = 0
def check(what, x):
    global n; n += 1; print("ok  " if x else "FAIL", what, flush=True)
    if not x: sys.exit(1)
def halts(f, word):
    try: quiet(f); return False
    except SystemExit as e: return word in str(e)
def quiet(f):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): f()
    return b.getvalue()
M.time.sleep = lambda s: None; ONE = timedelta(1); DAY0 = date(2026, 1, 1); rnd = random.Random(3); PX = [20000.]
while len(PX) < 24 * 700: PX.append(PX[-1] * math.exp(rnd.gauss(.0002, .004)))
coin = lambda t: PX[int((t - datetime(2026, 1, 1, tzinfo=timezone.utc)).total_seconds() // 3600)]
NOW = [None]; REFUSE = set(); GAP = set(); SPLIT = {}; DIV = {}; CLOSED = set(); LATE1 = [None]; EDIT = {}; RULES = {}
M.clock = lambda: NOW[0]
M.candles = lambda a, b: [[int((a + timedelta(hours=i)).timestamp()), 0, 0, 0, coin(a + timedelta(hours=i + 1)), 0] for i in range(300) if a + timedelta(hours=i) <= b]
def fred(a, b):
    o = "observation_date,DTB3\n"; d = a
    while d < b - ONE: o += f"{d},{'' if d.isoformat() in ('2027-01-01',) else 4.0}\n" if d.weekday() < 5 else ""; d += ONE
    return o if o.count("\n") > 1 else "observation_date,DTB3\n1954-01-04,1.33\n"      # nothing new: FRED sends its history
M.fred = fred; base = {"IBIT": 30, "FBTC": 45, "BITI": 22, "GLDM": 70, "PHYS": 27, "SHRIX": 9, "BTC=F": 1}
def yahoo(y, a, b):
    if y in REFUSE: raise M.Late("Yahoo answers 429")
    R = {}; d = a
    while d <= b:
        if M.nyse(d) and (d, y) not in GAP and d not in CLOSED:
            c = coin(datetime(d.year, d.month, d.day, 21, tzinfo=timezone.utc)); k = c / 20000; p = dict(IBIT=30 * k, FBTC=45 * k, BITI=22 / k, GLDM=70 + d.toordinal() % 7, PHYS=27 + d.toordinal() % 3, SHRIX=9 + (d - DAY0).days * .001).get(y, c * 1.004); s = math.prod(v for (z, q), v in SPLIT.items() if q == y and z <= d); R[d] = (p / s, DIV.get((d, y), 0.), SPLIT.get((d, y), 1.))
        d += ONE
    return R
REAL = M.yahoo; M.yahoo = yahoo
def logs(T_):
    """the two running tests: decisions at every mark, days with a made-up return"""
    if RULES.get(T_["branch"]): raise M.Halt("STOP: the rules were changed")
    A = NOW[0]; dec = []; day = []; t = datetime(2026, 12, 24, tzinfo=timezone.utc)
    models = [T_["mint"]] + ([T_["new"]] if "new" in T_ else [])
    while t <= A - timedelta(minutes=10):
        for m in models: dec.append(dict(decision_utc=t.strftime("%Y-%m-%dT%H:%M:%SZ"), model=m, book=f"btc {t:%H}", held_weight="0.5", volatility="0.03", cost_actual="0", note=""))
        if t.hour == 6:
            q = t.date() - ONE
            while not M.nyse(q): q -= ONE
            for m in models: dec.append(dict(decision_utc=t.strftime("%Y-%m-%dT%H:%M:%SZ"), model=m, book="gold", held_weight="0.7", volatility="0.01", cost_actual="0", note=str(q)))
        t += timedelta(hours=6)
    d = date(2026, 12, 24)
    while d < A.date() and A.hour >= 6:
        r = random.Random(d.toordinal()); x = dict(day=str(d), candidate=repr(r.gauss(.0005, .008)), champion=repr(r.gauss(.0004, .009)), void="", hash=f"h{d}"); x.update(EDIT.get((T_["branch"], str(d)), {}))
        if not (T_ is M.V1 and LATE1[0] and d >= LATE1[0]): day.append(x)
        d += ONE
    return dec, day
M.tests = logs
def fresh(name):
    M.LOG = f"{T}/{name}/log"; M.CRASHLOG = f"{T}/{name}/crash"; os.makedirs(M.LOG); os.makedirs(M.CRASHLOG); json.dump(M.frozen(), open(M.LOG + "/frozen.json", "w")); [x.clear() for x in (REFUSE, GAP, SPLIT, DIV, CLOSED, EDIT, RULES)]; LATE1[0] = None
at = lambda d, h=12: datetime(d.year, d.month, d.day, h, 20, tzinfo=timezone.utc)
def go(d, h=12): NOW[0] = at(d, h); return quiet(M.run)
rows = lambda: list(csv.DictReader(open(M.LOG + "/daily.csv"))) if os.path.exists(M.LOG + "/daily.csv") else []
bare = lambda R: [{k: v for k, v in r.items() if k not in ("prev", "hash")} for r in R]
eq = lambda R, b: [float(r["equity"]) for r in R if r["book"] == b]
H27 = {"2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24", "2028-01-17", "2028-04-14", "2026-12-25"}
check("New York holidays", all(not M.nyse(M.D(x)) for x in H27) and sum(M.nyse(date(2027, 1, 1) + timedelta(i)) for i in range(365)) == 251); check("contract ends", M.expiry(date(2027, 1, 29)) == date(2027, 1, 29) and M.expiry(date(2027, 1, 30)) == date(2027, 2, 26) and M.expiry(date(2027, 12, 31)) == date(2027, 12, 31))
class Web:                                                             # Yahoo's own form: days before a split are restated
    def __init__(s, d): s.d = d
    def read(s): return json.dumps(s.d).encode()
tm = lambda d: int(datetime(2027, 1, d, 9, 30, tzinfo=M.NY).timestamp()); keep_ = M.urllib.request.urlopen; M.urllib.request.urlopen = lambda *a, **k: Web(dict(chart=dict(result=[dict(timestamp=[tm(4), tm(5), tm(6)], indicators=dict(quote=[dict(close=[10., None, 11.])]), events=dict(dividends={"a": dict(amount=.5, date=tm(4))}, splits={"b": dict(date=tm(6), numerator=2, denominator=1)}))])))
check("prices before a split are put back", REAL("X", date(2027, 1, 4), date(2027, 1, 6)) == {date(2027, 1, 4): (20., 1., 1.), date(2027, 1, 6): (11., 0., 2.)}); M.urllib.request.urlopen = keep_
fresh("one"); check("nothing before the start", "not started" in go(date(2027, 1, 1))); end = date(2027, 2, 20); o = go(end); one = rows(); check("50 days in one run", len(one) == 50 * 7 and "50 days added" in o); check("second run adds nothing", "0 days added" in go(end) and rows() == one); quiet(M.verify)
fresh("many"); d = date(2027, 1, 2)
while d <= end: go(d); d += ONE
check("a run every day gives the same rows", bare(rows()) == bare(one)); I = {b: eq(one, b) for b in M.BOOKS}; go(end, 13); check("FRED's old history is not taken for news", min(k for k, _ in M.Known(M.read("inputs", M.IN)).d["bill"]) > "2026-11"); check("all start at $10,000 and move", all(9000 < v[0] < 11000 and len(set(v)) > 40 for v in I.values())); check("shares of companies add up to one", all(abs(sum(json.loads(r["at"]).values()) - 1) < 2e-3 for r in one))
q = 1.; r1 = {str(date(2027, 1, 1) + timedelta(i)): None for i in range(31)}; a, b = 6000., 4000.
for r in [r for r in one if r["book"] == "Best MINT"][:31]: a *= 1 + float(r["return"]); b *= 1 + (.04 - .001) / 365
check("60% account by hand, January", abs(a + b - I["60% Best MINT + T-bills"][30]) < .01)
fresh("refused"); REFUSE |= {"GLDM"}; go(date(2027, 1, 7)); k = len(rows()); check("a refused price: holiday and weekend are written, the first session waits", k == 3 * 7); o = go(date(2027, 1, 12)); check("LATE is said", "LATE" in o and "GLDM" in o); REFUSE.clear(); go(end); check("caught up later with the same rows", bare(rows()) == bare(one))
fresh("gap"); x = date(2027, 1, 13); GAP.add((x, "GLDM")); go(x + 2 * ONE); check("a gap waits first", rows()[-1]["day"] == "2027-01-12"); go(end); G = [r for r in rows() if r["day"] == str(x)]; check("later the gap is said, not filled", all("no close at the source for GLDM" in r["note"] for r in G) and float(next(r for r in G if r["book"] == "CORE")["gold"]) == 0)
fresh("closed"); CLOSED.add(x); go(end); check("unplanned closing: fund values stand still", all(float(r["gold"]) == 0 for r in rows() if r["day"] == str(x) and r["book"].startswith("CORE")) and rows()[-1]["day"] == str(end - ONE))
fresh("split"); SPLIT[date(2027, 1, 20), "IBIT"] = 2.; go(end); check("a share split changes nothing but rounding", max(abs(u / v - 1) for u, v in zip(eq(rows(), "CORE"), I["CORE"])) < 2e-3)
fresh("payout"); DIV[date(2027, 1, 20), "SHRIX"] = .9; go(end); u, v = eq(rows(), "CORE"), I["CORE"]; sh = 1000 / 9.3; check("a payout is booked once", 80 < u[25] - v[25] < 110 and eq(rows(), "SPREAD") == I["SPREAD"])
fresh("hour"); OLD_ = M.candles; hole = int(datetime(2027, 1, 14, 11, tzinfo=timezone.utc).timestamp()); M.candles = lambda a, b: [r for r in OLD_(a, b) if r[0] != hole]; go(end); K_ = M.Known(M.read("inputs", M.IN)); check("an hour without a trade: the trade before it", K_.num("cb", "2027-01-14T12") == coin(datetime(2027, 1, 14, 11, tzinfo=timezone.utc)) and rows()[-1]["day"] == str(end - ONE)); M.candles = OLD_
fresh("late"); LATE1[0] = date(2027, 2, 1); go(date(2027, 2, 5)); check("a silent test: the days wait", rows()[-1]["day"] == "2027-01-31"); go(date(2027, 2, 12)); R = rows(); check("after a week the same rule's other log is used and said", R[-1]["day"] == "2027-02-11" and "silent" in R[-1]["note"] and not any(map(M.counted, R)))
fresh("crash"); mk = lambda s: int(datetime.fromisoformat(s + "+00:00").timestamp() // 60); L = []; prev = "0" * 64
def line(**d):
    d["n"] = len(L) + 1; d["prev"] = prev; d["hash"] = __import__("hashlib").sha256(json.dumps(d, sort_keys=True, separators=(",", ":")).encode()).hexdigest(); L.append(d); open(M.CRASHLOG + "/2027-01.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L))
line(type="run", ok=True, to_minute=mk("2027-01-05T09:00")); o = go(date(2027, 1, 7)); check("days wait for the crash record", rows()[-1]["day"] == "2027-01-04" and "crash record" in o)
fill = lambda i, share, net, t: (line(type="fill", form="C", id=i, trades=dict(delay5={"100": share})), line(type="exit", form="C", id=i, weight=.005, net_small_account=net, net_research=net, net_lowest_tier=net, time=t))
fill("a", 1., .04, "2027-01-05T12:00:00Z"); fill("b", .5, .02, "2027-01-05T13:00:00Z"); line(type="run", ok=True, to_minute=mk("2027-01-06T01:00")); go(date(2027, 1, 7)); R = [r for r in rows() if r["day"] == "2027-01-05"]; c = {r["book"]: float(r["crash"]) for r in R}; E = {r["book"]: float(r["equity"]) for r in rows() if r["day"] == "2027-01-04"}
check("two sales: weight x share x gain on the whole account", all(abs(c[b] / E[b] - (.005 * .04 + .005 * .5 * .02)) < 1e-7 for b in ("CORE", "GROWTH")) and c["Best MINT"] == 0); fill("c", 1., .03, "2027-01-05T14:00:00Z"); check("lines after the last whole block are not used", "0 days" in go(date(2027, 1, 7))); line(type="run", ok=True, to_minute=mk("2027-01-07T01:00")); go(date(2027, 1, 7)); R = [r for r in rows() if r["day"] == "2027-01-06" and r["book"] == "CORE"]; check("a sale known late is booked on the next day, once", abs(float(R[0]["crash"]) - .005 * .03 * E["CORE"]) < .02)
M.LOG = f"{T}/one/log"; M.CRASHLOG = f"{T}/one/crash"
for f, word in (("inputs", "altered"), ("daily", "altered")):
    p = f"{M.LOG}/{f}.csv"; s = open(p).read(); t = s.splitlines(True); u = t[40]; t[40] = u.replace("0", "1", 1); open(p, "w").write("".join(t)); check(f"an altered row in {f}.csv stops the run", halts(lambda: go(end), word)); t[40] = ""; open(p, "w").write("".join(t)); check("a removed row too", halts(lambda: go(end), "altered")); open(p, "w").write(s[:-20]); check("half a line too", halts(lambda: go(end), "half a line")); open(p, "w").write(s)
R = M.read("daily", M.OUT); s = open(M.LOG + "/daily.csv").read(); R[-7]["equity"] = "10999.000000"; os.remove(M.LOG + "/daily.csv"); M.append("daily", M.OUT, [], R); check("a row rewritten with a new chain comes out differently", halts(lambda: go(end), "differently")); open(M.LOG + "/daily.csv", "w").write(s)
EDIT[M.V1["branch"], "2027-01-10"] = dict(hash="other"); check("a changed day in a running test stops the run", halts(lambda: go(end), "was changed")); EDIT.clear(); RULES[M.L2["branch"]] = 1; check("changed rules of a running test stop the run", halts(lambda: go(end), "rules")); RULES.clear()
json.dump({"RULES.md": "x", "mix.py": "y"}, open(M.LOG + "/frozen.json", "w")); check("changed own rules stop the run", halts(lambda: go(end), "frozen")); check("no early look", halts(M.look, "allowed after")); check("Student's t", abs(M.tail(2.718, 11) - .01) < 1e-4 and abs(M.tail(-1.796, 11) - .95) < 1e-3)
# ---- added by the reviewer (review/books)
fresh("back"); LATE1[0] = date(2027, 2, 1); PUSHED = M.tests
def unsent(T_):
    a, b = PUSHED(T_); return ([r for r in a if T_ is not M.V1 or LATE1[0] is None or r["decision_utc"][:10] < str(LATE1[0])], b)
w_ = lambda T_: ([dict(r, held_weight="0.9" if T_ is M.V1 and r["decision_utc"][:10] >= "2027-02-02" else r["held_weight"]) for r in unsent(T_)[0]], unsent(T_)[1])
M.tests = w_; go(date(2027, 2, 12)); k = len(rows()); LATE1[0] = None; go(date(2027, 2, 13)); check("decisions of a silent test that arrive late do not stop the record", len(rows()) == k + 7); M.tests = PUSHED
check("half days", [str(d) for d in (date(2027, 1, 1) + timedelta(i) for i in range(1096)) if M.half(d)] == ["2027-11-26", "2028-07-03", "2028-11-24", "2029-07-03", "2029-11-23", "2029-12-24"])
fresh("latepay"); q = date(2027, 1, 20); go(q + ONE); DIV[q, "SHRIX"] = .9; go(end); u = eq(rows(), "CORE"); L_ = [r for r in rows() if "booked late" in r["note"]]; check("a payout named a day late is booked once", 80 < u[25] - v[25] < 110 and {r["day"] for r in L_} == {"2027-01-21"}); quiet(M.verify)
fresh("latesplit"); KEEP = M.yahoo
def nameless(y, a, b): return {d: (c * (.5 if y == "IBIT" and d >= q else 1), dv, 1.) for d, (c, dv, s) in KEEP(y, a, b).items()}
def named(y, a, b): return {d: (c * (.5 if y == "IBIT" and d >= q else 1), dv, 2. if y == "IBIT" and d == q else s) for d, (c, dv, s) in KEEP(y, a, b).items()}
M.yahoo = nameless; o = go(q + ONE); check("a halved price without a split waits", rows()[-1]["day"] == str(q - ONE) and "names no split" in o); M.yahoo = named; go(end); check("and is right when the split is named", max(abs(a / b - 1) for a, b in zip(eq(rows(), "CORE"), I["CORE"])) < 2e-3); M.yahoo = KEEP
fresh("ended"); line_ = L; L = []; prev = "0" * 64; line(type="run", ok=True, to_minute=mk("2027-01-20T01:00")); go(date(2027, 1, 30)); check("a crash record that ended: one wait, then zero at once", rows()[-1]["day"] == "2027-01-29" and not any(map(M.counted, rows())))
# ---- added with AP's change of the judged form: the insurance fund cannot stop or change the judged account
fresh("nofund"); REFUSE.add("SHRIX"); go(date(2027, 1, 9)); check("without the insurance fund the first session waits a week", rows()[-1]["day"] == "2027-01-03")
go(end); R = rows(); check("then the record goes on", R[-1]["day"] >= str(end - timedelta(9)))
check("every account without the fund is the same as in a normal run", all(eq(R, b) == I[b][:len(eq(R, b))] for b in M.BOOKS if b != "CORE"))
check("the days without it are said", sum("no close at the source for SHRIX" in r["note"] for r in R) > 100); quiet(M.verify)
REFUSE.clear(); go(end + ONE); check("the fund's return does not alter written days", rows()[:len(R)] == R)
check("a missing close of any other fund still counts", M.counted({"note": "no close at the source for GLDM SHRIX"}) and M.counted({"note": "payout of IBIT from 2027-01-20 booked late"}))
check("two questions, CORE with the fund and SPREAD for information", tuple(M.judge(one)) == ("CORE without SHRIX", "GROWTH", "CORE", "SPREAD") and M.JUDGED == ("CORE without SHRIX", "GROWTH") and M.SCALE["CORE without SHRIX"] == M.SCALE["CORE"] == .613 and M.PASS == .05 / 6)
M.LOG = f"{T}/many/log"; check("the report prints", "GROWTH" in quiet(M.report)); shutil.rmtree(T); print(n, "tests passed")
