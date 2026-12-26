from plant import *
S = "2027-01-10"; E = "2027-01-15"; M6, M0 = at(2027, 1, 12, 6), at(2027, 1, 12)

def test_P01_a_zero_price_is_refused(case):
    w = case(S, "2027-01-13", plant=coins(M6, 0), outside=True); assert case.off(w, "ref", "refined") == case.off(w, "mix", "SPREAD") == 0 and w.heard("v1", "CRASH")

@present("M5", repaired=False)
@pytest.mark.parametrize("m", [-1, 10, 1.3])
def test_P02_P04_P09_a_wrong_coinbase_price_does_not_enter_the_benchmark(case, m):
    w = case(S, E, plant=coins(M0, m), refs=False); assert abs(case.off(w, "mix", "Best MINT")) < .5

@present("M5")
def test_P02_P04_P09_a_wrong_coinbase_price_is_said_and_kept_out_of_own_accounts(case):
    """same fault, only MIX's own hourly prices: REF warns today, MIX does not"""
    for m in (-1, 10): w = case(S, E, plant=coins(M6, m, ("coin1h",)), refs=False); assert abs(case.off(w, "mix", "SPREAD")) < 1 and any("Bitcoin price" in n for n in w.notes("mix", "SPREAD").values()) or m < 0 and abs(case.off(w, "mix", "SPREAD")) < 1

@present("M5")
def test_P03_not_a_number_is_refused(case):
    w = case(S, "2027-01-14", plant=coins(M6, float("nan"), ("coin1h",)), mixs=False); assert all(float(r["equity"]) == float(r["equity"]) for r in w.rows("ref"))

@present("M5")
def test_P08_P09_two_sources_apart_get_time_before_the_price_is_saved_for_good(case):
    """one day of disagreement, put right by the source on the next day"""
    f = coins(M0, 1.3, ("coin1h",)); g = lambda w: (f(w), w.faults.append((lambda h: lambda k, i, x: h(k, i, x) if i["now"] < at(2027, 1, 14) else x)(w.faults.pop()))); w = case(S, E, plant=g, mixs=False); assert abs(case.off(w, "ref", "refined")) < .05

def test_P08_one_source_off_3_percent_is_small(case):
    w = case(S, E, plant=coins(M6, 1.029)); assert abs(case.off(w, "ref", "refined")) < .6 and abs(case.off(w, "mix", "CORE without SHRIX")) < .1

def test_P09_ref_says_when_the_sources_disagree(case):
    w = case(S, "2027-01-17", plant=coins(M6, 1.3, ("coin1h",)), mixs=False); assert "contract over 3%" in w.notes("ref", "refined")["2027-01-12"] and any("TELL: odd price" in x[3] for x in w.heard("ref"))

def test_P10_revised_history_is_not_taken(case):
    f = coins(M6, 1.05); w = case(S, E, plant=lambda w: (f(w), w.faults.append((lambda h: lambda k, i, x: h(k, i, x) if i["now"] > at(2027, 1, 13, 14) else x)(w.faults.pop())))); assert abs(case.off(w, "ref", "refined")) < 1e-9 and case.off(w, "mix", "CORE") == 0 and any("REVISED" in x[3] for x in w.heard("v1"))

@present("M5", repaired=False)
def test_P05_gold_close_x100_is_refused(case):
    w = case(S, E, plant=close("GC=F", "2027-01-12", 100)); assert abs(case.off(w, "mix", "Best MINT")) < .5

@present("M8")
def test_P05_the_outside_check_sees_a_wrong_price_in_the_running_tests(case):
    w = case(S, "2027-01-13", plant=close("GC=F", "2027-01-12", 100), outside=True, refs=False, mixs=False); assert w.alarm

@present("M7")
def test_P13_a_fund_close_x10_is_marked(case):
    """waits five days for a split, then saves it without a word"""
    w = case(S, "2027-01-19", plant=close("IBIT", "2027-01-12", 10), refs=False, ups=False); assert "2027-01-12" in w.notes("mix", "CORE without SHRIX"), case.off(w, "mix", "CORE without SHRIX")

def test_P13_a_fund_close_30_percent_wrong_passes_for_a_day_and_goes(case):
    w = case(S, E, plant=close("IBIT", "2027-01-12", 1.3), refs=False, ups=False); assert 2 < case.off(w, "mix", "CORE without SHRIX") < 12 and abs(case.off(w, "mix", "CORE without SHRIX", False)) < .05

@present("M13", repaired=False)
def test_P12_a_wrong_quote_at_a_trade_is_refused(case):
    w = case("2027-01-29", "2027-02-02", plant=change("ticker", lambda i, x: x.update(bid=str(float(x["bid"]) * 1.1), ask=str(float(x["ask"]) * 1.1))), refs=False); assert abs(case.off(w, "mix", "Best MINT")) < .5

def test_P14_an_empty_part_of_the_300_days(case):
    """a 75-day hole in old prices passes unseen in both tests (373 days are fetched, 200 and 260 are enough); hardly any effect, and from 22 January their own record covers the 30-day signal"""
    f = lambda k, i, x: [r for r in x if not M6 - 160 * DAY < T.datetime.fromtimestamp(r[0], UTC) < M6 - 85 * DAY] if k == "coin6h" else x
    w = case(S, "2027-01-13", plant=lambda w: w.faults.append(f)); assert not w.heard("l2", "CRASH") and not w.heard("v1", "CRASH") and abs(case.off(w, "ref", "refined")) < .1

@present("M11", repaired=False)
def test_P15_gold_close_of_31_december_published_late(case):
    """Best MINT books the session on 1 January, REF starts after it: the move of one session is counted on one side only"""
    w = case("2026-12-31", "2027-01-04", plant=close("GC=F", "2026-12-31", None, at(2027, 1, 1, 8))); d = lambda k, b: case.off(w, k, b); assert abs(d("mix", "Best MINT") - d("ref", "refined")) < .05

def test_P16_P17_funding_x100_and_old_t_bill_rate_are_small(case):
    w = case(S, "2027-01-14", plant=change("funding", lambda i, x: [r.update(relativeFundingRate=r["relativeFundingRate"] * 100) for r in x["rates"] if r["timestamp"][:10] == "2027-01-12"])); assert abs(case.off(w, "ref", "refined")) < .3 and abs(case.off(w, "mix", "Best MINT")) < .3

@pytest.mark.parametrize("kind", ["funding", "yahoo:^IRX", "yahoo:GC=F", "fred", "coin1h", "mark", "yahoo:GLDM"])
def test_F08_F09_a_source_silent_for_four_days_is_caught_up(case, kind):
    w = case(S, "2027-01-16", plant=dead(kind, at(2027, 1, 11), at(2027, 1, 14, 18)), ups=kind in ("funding", "yahoo:^IRX", "yahoo:GC=F")); assert case.last(w, "ref") == case.last(w, "mix") == "2027-01-15" and abs(case.off(w, "ref", "refined")) < .02 and abs(case.off(w, "mix", "CORE without SHRIX")) < .02

@present("M1")
def test_F09_a_dead_kraken_price_source_does_not_end_ref(case):
    """RULES.md: "After that a silent source must not end the test". It holds for an empty answer, not for a refusal (HTTP 403, 404, 451, 503)"""
    w = case(S, "2027-01-20", plant=dead("mark", at(2027, 1, 11), code=451), ups=False, mixs=False); assert case.last(w, "ref") >= "2027-01-16"

@present("M1")
def test_F08_a_dead_t_bill_source_does_not_end_ref(case):
    w = case(S, "2027-01-20", plant=dead("yahoo:^IRX", at(2027, 1, 11)), ups=False, mixs=False); assert case.last(w, "ref") >= "2027-01-16"

def test_F09_kraken_empty_answers_are_bridged_as_the_rules_say(case):
    w = case(S, "2027-01-16", plant=answer("mark", dict(error="x")), ups=False, mixs=False); assert case.last(w, "ref") == "2027-01-13" and "without a Kraken price" in w.notes("ref", "refined")["2027-01-12"] and abs(case.off(w, "ref", "refined")) < .1

@present("M1u", repaired=False)
def test_F09_a_dead_funding_source_does_not_end_the_upstream_tests(case):
    """FWD-V1 and FWD-LONG200 have no way out, so all four records stop"""
    w = case(S, "2027-01-20", plant=dead("funding", at(2027, 1, 11), code=404), mixs=False, refs=False); assert max(r["day"] for r in w.rows("v1")) >= "2027-01-12"

@present("M4", repaired=False)
def test_U13_six_hours_without_a_trade_at_coinbase_do_not_end_all_four(case):
    f = lambda k, i, x: [r for r in x if r[0] != M6.timestamp()] if k == "coin6h" else x; w = case(S, "2027-01-18", plant=lambda w: w.faults.append(f), outside=True); assert any("FWD-REFINED" in a for a in w.alarm); assert case.last(w, "ref") >= "2027-01-13"

def test_U13_repair_by_hand_without_touching_a_frozen_file(case):
    """the missing mark is entered once in the two tests' own price records (data/btc_6h.json), with the last trade before it; everything goes on"""
    f = lambda k, i, x: [r for r in x if r[0] != M6.timestamp()] if k == "coin6h" else x
    def mend(w):
        for p in (f"{V1}/v14", L2): edit(w, f"{p}/data/btc_6h.json", lambda s: json.dumps(dict(sorted((json.loads(s) | {"2027-01-12T12:00:00Z": coin(M6)}).items())), indent=0))
    w = case(S, "2027-01-14", plant=lambda w: w.faults.append(f)); mend(w); w.go(at(2027, 1, 14, 18), at(2027, 1, 15, 18)); assert case.last(w, "ref") == case.last(w, "mix") == "2027-01-14" and not w.outside(at(2027, 1, 15, 13, 21))

@present("M10")
def test_F10_t_bill_source_silent_on_the_first_run_only_waits(case):
    w = case("2026-12-31", "2027-01-05", plant=dead("fred", at(2027, 1, 1), at(2027, 1, 3)), refs=False); assert case.last(w, "mix") == "2027-01-04" and case.off(w, "mix", "CORE") == 0; assert not w.heard("mix", "STOP")

def test_P06_a_price_that_stands_still_passes_and_mends_itself(case):
    """twelve hours of the same Coinbase price: taken, no remark while Kraken is within 3%, nothing left when the true price returns"""
    a, b = at(2027, 1, 12, 7).timestamp(), at(2027, 1, 12, 19).timestamp(); f = change("coin1h", lambda i, x: [r.__setitem__(4, coin(at(2027, 1, 12, 7))) for r in x if a <= r[0] < b]); w = case(S, E, plant=f); assert abs(case.off(w, "ref", "refined")) < .5 and abs(case.off(w, "ref", "refined", False)) < .1

def test_P07_a_candle_with_a_wrong_time_stamp_counts_as_missing(case):
    f = change("mark", lambda i, x: [c.update(time=c["time"] + 1800000) for c in x["candles"] if c["time"] / 1000 == M6.timestamp()]); w = case(S, "2027-01-13", plant=f, ups=False, mixs=False); assert "2027-01-12" > case.last(w, "ref") and any("lacks an hour" in x[3] for x in w.heard("ref"))
