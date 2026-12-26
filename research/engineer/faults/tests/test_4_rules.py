from plant import *
import math, statistics

def inputs(F, n, size=0., px=lambda h: 100., mark=None, high=None, start=None, **k):
    """saved days of FWD-REFINED, made by hand. px(h): the coin price at hour h since the start"""
    mark = mark or px; out = []; s = start or F.START
    for i in range(n):
        d = s + i * DAY; H = [24 * i + h for h in range(25)]; m = [mark(h) for h in H]
        r = dict(day=str(d), source="FWD-V1", best_mint=0., size=[size] * 4, vol=[.02] * 4, gap=[None] * 4, price=[px(h) for h in H], contract=m, high=[(high or (lambda h: 0))(h) or max(mark(h), mark(h + 1)) for h in H[:24]], low=[min(mark(h), mark(h + 1)) for h in H[:24]], funding=0., bill=0., gold_to=str(d), gold=[], funds=[], notes=[], fund_notes=[])
        if not i: r.update(gold_before=["x", 100., 0.], funds_before=["x", 1., 0.])
        r.update(k); out.append(r)
    return out
def judged(F, I): return [r for r in F.walk(I) if r["book"] == "refined"]

# ---------------------------------------------------------------- R04, the repairs of Round IV in refined.py
def test_R04_1_funds_are_sold_first(base):
    F = base.w.program("ref"); a = F.Account(10000.); a.set_up(100.); a.bitcoin(100., 0., .02, True); a.dollars -= a.q * 0; px = 200.; a.dollars += a.q * 100; cx = a.cx; ck = a.ck; a.bitcoin(px, 0., .02, True); E = a.value(px)
    assert a.ck < .7 * ck and a.cx * px >= .24 * E * .99 and abs((a.cx + a.ck) * px / E - .375) < .01
    b = F.Account(10000., dict(F.P, funds_first=False)); b.set_up(100.); b.bitcoin(100., 0., .02, True); b.dollars += b.q * 100; b.bitcoin(px, 0., .02, True); assert b.cx < a.cx      # without the repair the security of the short is sold

def test_R04_2_after_a_failed_exchange_is_not_simulated_and_said(base):
    F = base.w.program("ref"); assert not any("fail" in n for n in dir(F.Account)) and "no failure is simulated" in " ".join(open(f"{base.w.dir}/{REF}/RULES.md").read().split())

def test_R04_3_refill_under_20_percent(base):
    F = base.w.program("ref")
    for share, due in ((.199, True), (.201, False)): a = F.Account(10000.); a.cash = 10000 - 100 * share * 100; a.cx = 100 * share; a.check(16, 100., 40); assert (a.due == 40) is due
    a = F.Account(10000.); a.cx = 19.; a.ck = 18.5; a.cash = 10000 - 3750; a.check(16, 100., 40); a.deliver(39, 100.); assert a.cx == 19.; a.deliver(40, 100.); assert abs(a.cx - 24) < 1e-9 and abs(a.cx + a.ck - 37.5) < 1e-9

def test_R04_4_no_coins_on_credit(base):
    F = base.w.program("ref"); a = F.Account(10000.); a.cx, a.ck, a.q, a.cash = 20., 10., -30., 7000.; d = a.dollars; a.bitcoin(100., 0., .02, True); assert abs(a.cx + a.ck - 37.5) < .05 and abs(a.cx - 20) < 1e-9 and a.dollars > d - 20      # dollars there cover nothing: all bought in the funds

def test_R04_5_debt_costs_t_bills_plus_5_with_no_limit(base):
    F = base.w.program("ref"); a = F.Account(0.); a.dollars = -1000.; a.hour(100, 100, 100, 100, 100, 100, .04 / 365, 0.); assert abs(-a.dollars / 1000 - 1 - .09 / 8760) < 1e-9; a = F.Account(-1000.); a.hour(100, 100, 100, 100, 100, 100, .04 / 365, 0.); assert abs(-a.cash / 1000 - 1 - .09 / 8760) < 1e-9

def test_R04_6_7_low_funding_option_and_crash_dollars_are_not_in_this_account(base):
    s = open(f"{base.w.dir}/{REF}/RULES.md").read(); assert "Low funding rule:** off" in s and "crash" not in open(f"{base.w.dir}/{REF}/refined.py").read().lower().replace("cut off by a crash", "")

def test_reopening_after_a_forced_closing_and_the_exposure_between(base):
    F = base.w.program("ref"); jump = lambda h: 100. if h < 32 else 300.; I = inputs(F, 6, px=jump); R = judged(F, I); assert R[1]["closed_by_exchange"] != "0" and float(R[1]["coins_at_exchanges"]) > 0 and "on its way" in R[1]["note"] and float(R[2]["contract"]) == 0 and float(R[4]["contract"]) < 0
    a = F.Account(10000.); a.set_up(100.); a.bitcoin(100., 0., .02, True); a.hour(100, 300, 100, 300, 300, 100, 0., 0.); assert a.closed == 1 and a.q == 0 and a.bare; a.bitcoin(300., 0., .02, False); assert a.q < 0 and not a.bare      # 0 to 6 hours with the coins alone, said by TELL and in the row

# ---------------------------------------------------------------- forced closing with bad or missing mark prices
def test_R01_an_hour_of_mark_prices_missing_at_the_jump(base):
    """the jump stays in the next close, so the closing is still seen; only a spike inside the missing hour is not"""
    w = base.w; F = w.program("ref"); keep = list(w.faults); Clock.t = at(2027, 2, 1, 12); d = T.date(2027, 1, 12); g = at(2027, 1, 12, 9).timestamp()
    change("mark", lambda i, x: x.update(candles=[c for c in x["candles"] if c["time"] / 1000 != g]))(w)
    try:
        with pytest.raises(F.Late): F.contract_prices(d)
        p = F.coin_prices(d); m, h, l, gone = F.contract_prices(d, p); assert gone == 1 and abs(m[10] / p[10] - m[9] / p[9]) < 1e-9 and h[9] == max(m[9], m[10])
    finally: w.faults[:] = keep

@present("M9")
def test_P11_one_wrong_high_at_kraken_is_marked(case):
    """in a month without trend the short is full: a single false high x3 closes it and books the loss for good"""
    f = change("mark", lambda i, x: [c.update(high=str(float(c["high"]) * 3)) for c in x["candles"] if c["time"] / 1000 == at(2027, 1, 12, 9).timestamp()])
    w = case("2027-01-10", "2027-01-14", plant=f, ups=False, mixs=False); assert "2027-01-12" in w.notes("ref", "refined")

def test_P11_size_of_that_fault(base):
    F = base.w.program("ref"); f = lambda h: 300. if h == 33 else 0; a, b = (judged(F, inputs(F, 3, high=z))[-1] for z in (None, f)); assert -80 < points(float(b["equity"]), float(a["equity"])) < -60

# ---------------------------------------------------------------- looks
def ledger(F, days, gap=lambda i: 0., note=lambda i: ""):
    I = inputs(F, days)
    for i, r in enumerate(I): r["best_mint"] = gap(i); r["notes"] = [note(i)] if note(i) else []
    os.makedirs(F.LOG, exist_ok=True); [os.remove(f"{F.LOG}/{x}") for x in ("inputs.jsonl", "daily.csv") if os.path.exists(f"{F.LOG}/{x}")]; old = []; [F.add_input(old, r) for r in I]; F.write_rows([], list(F.walk(old)))
def test_R02_R03_looks(base):
    w = World(name="looks"); F = w.program("ref"); r = random.Random(1); g = [r.gauss(0, 1e-4) for _ in range(500)]
    try:
        ledger(F, 364, lambda i: g[i]); assert "NO LOOK: 11" in w.run("ref", at(2028, 1, 1), "look")[1]
        ledger(F, 366, lambda i: g[i]); a = w.run("ref", at(2028, 1, 2), "look")[1]; assert "LOOK after 12 months" in a and a == w.run("ref", at(2028, 1, 2), "look")[1]
        ledger(F, 420, lambda i: g[i]); assert w.run("ref", at(2028, 3, 1), "look")[1].split("LOOK")[1] == a.split("LOOK")[1]                                  # asked again later: the same twelve months, the same answer
        ledger(F, 366, lambda i: g[i], lambda i: "odd" if i % 19 == 0 else ""); assert "INVALID" in w.run("ref", at(2028, 1, 2), "look")[1]
        ledger(F, 366, lambda i: g[i], lambda i: "same rule read from FWD-LONG200"); assert "INVALID" not in w.run("ref", at(2028, 1, 2), "look")[1]
        M = w.program("mix"); assert w.run("mix", at(2027, 6, 1), "look")[0] == "STOP"
    finally: w.close()

# ---------------------------------------------------------------- the owner's rules
def test_R05_decisions_are_logged_after_their_price_and_before_the_next(base):
    for k in ("v1d", "l2d"):
        for r in base.w.rows(k): z = lambda n: T.datetime.fromisoformat(r[n].replace("Z", "+00:00")); assert z("newest_input_utc") <= z("decision_utc") <= z("logged_utc") <= z("decision_utc") + T.timedelta(minutes=60)
@pytest.mark.skipif(not os.path.isdir(f"{SRC}/1hg7pr/.git"), reason="needs the clone")
def test_R05_the_real_logs_reached_github_within_the_hour():
    """times only, no result. GitHub's commits are the outside proof that the log's own times are true"""
    import csv
    for b, f in (("1hg7pr", f"{V1}/v14/log/decisions.csv"), ("5ehhq1", f"{L2}/log/decisions.csv")):
        s = {r["decision_utc"] for r in csv.DictReader(open(f"{SRC}/{f}"))}; c = [T.datetime.fromisoformat(x) for x in subprocess.run(["git", "-C", f"{SRC}/{b}", "log", "--format=%cI"], capture_output=True, text=True).stdout.split()]
        z = [T.datetime.fromisoformat(x.replace("Z", "+00:00")) for x in s]; seen = [t for t in z if t >= min(c) - HOUR]; assert seen and all(any(t <= y <= t + HOUR for y in c) for t in seen)

def test_R06_same_day_and_money_for_all(base):
    w = base.w
    for k, n in (("ref", 2), ("mix", 7)):
        R = [r for r in w.rows(k) if r["day"] == "2027-01-01"]; assert len(R) == n == len({r["book"] for r in w.rows(k)})
        for r in R: assert abs(float(r["equity"]) / (1 + float(r["return"])) - 10000) < .01      # everybody starts from $10,000 at 00:00 on 1 January, whatever FWD-V1 did since 23 December
    v = {r["day"]: float(r["candidate"]) for r in w.rows("v1")}; e = 10000.
    for r in [r for r in w.rows("mix") if r["book"] == "Best MINT"]: e *= 1 + v[r["day"]]; assert abs(float(r["equity"]) - e) < .01
@present("N1", repaired=False)
def test_R06_every_account_starts_in_cash_as_the_rules_say(base):
    """MIX's RULES.md says "all starting in cash". Best MINT and GROWTH carry in whatever they hold on 1 January (nothing on 26 December); CORE buys at the close of 4 January"""
    R = {r["book"]: r for r in base.w.rows("mix") if r["day"] == "2027-01-02"}; assert float(R["Best MINT"]["coin_share"]) == float(R["CORE"]["coin_share"]) == 0

def test_R07_costs_are_charged_alike_where_the_trade_is_the_same(base):
    """REF pays the price Best MINT really got, the contract fee on the same scale, and shows every cost in the row"""
    F = base.w.program("ref"); a = F.Account(10000.); a.set_up(100.); a.bitcoin(100., 0., .02, True); c = a.cost; a.bitcoin(100., .8, .02, False, .001); E = 10000 - c; assert abs(a.cost - c - .4 * E * (.0005 + .001)) < .02
    R = [r for r in base.w.rows("ref") if r["book"] == "refined"]; assert abs(sum(float(r["cost"]) for r in R) - float(R[-1]["cost_to_date"])) < 1e-3 and all(float(r["cost"]) >= 0 for r in base.w.rows("mix"))

def test_R08_only_new_days_are_scored(base):
    for k in ("ref", "mix"): assert min(r["day"] for r in base.w.rows(k)) == "2027-01-01"
    assert min(r["day"] for r in base.w.rows("v1")) == "2026-12-23"
