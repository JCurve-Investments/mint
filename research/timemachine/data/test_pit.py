"""Leakage tests for the point-in-time store. Run: python3 -m pytest research/timemachine/data -q"""
import os, sys, json, random, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pit

NAMES = sorted(f[:-7] for f in os.listdir(pit.STORE) if f.endswith(".csv.gz"))


def test_store_has_core_series():
    for n in ["y_btc", "y_gold_fut", "k_btc_perp_1d", "k_paxg_perp_1d", "k_btc_funding_1h", "c_gold_cot", "f_dfii10"]:
        assert n in NAMES, n


def test_available_never_before_observation():
    for n in NAMES:
        for r in pit.series(n):
            assert r["available_at"] >= r["t"], (n, r["t"], r["available_at"])


def test_daily_bars_need_the_day_to_finish():
    for n in NAMES:
        if n.startswith(("y_", "k_")) and n.endswith(("_1d",)) or n.startswith("y_"):
            for r in pit.series(n)[:200]:
                assert pit.parse(r["available_at"]) - pit.parse(r["t"]) >= dt.timedelta(days=1), (n, r)


def test_load_never_returns_future_rows():
    rnd = random.Random(7)
    for n in NAMES:
        rows = pit.series(n)
        for _ in range(25):
            cut = rows[rnd.randrange(len(rows))]["available_at"]
            got = pit.load(n, cut)
            assert all(r["available_at"] <= cut for r in got)
            assert len(got) == sum(1 for r in rows if r["available_at"] <= cut)


def test_panel_value_known_at_decision_time():
    days, p = pit.panel(["y_btc", "y_gold_fut", "c_gold_cot", "f_dfii10"],
                        field={"y_btc": "close", "y_gold_fut": "close", "c_gold_cot": "mm_long", "f_dfii10": "value"},
                        start="2020-01-01", end="2020-03-01")
    # On a Monday 00:00 UTC decision, gold's latest known close is Friday's (no Saturday bar).
    d = days.index(dt.date(2020, 1, 6))
    fri = [r for r in pit.series("y_gold_fut") if r["t"].startswith("2020-01-03")][0]["close"]
    assert p["y_gold_fut"][d] == fri
    # Bitcoin on 2020-01-06 00:00 UTC knows the 2020-01-05 close, not the 2020-01-06 close.
    b5 = [r for r in pit.series("y_btc") if r["t"].startswith("2020-01-05")][0]["close"]
    assert p["y_btc"][d] == b5
    # COT for Tuesday 2020-01-07 is not known on Thursday 2020-01-09.
    thu = days.index(dt.date(2020, 1, 9))
    tue = [r for r in pit.series("c_gold_cot") if r["t"].startswith("2020-01-07")][0]["mm_long"]
    assert p["c_gold_cot"][thu] != tue


def test_cot_holiday_weeks_are_delayed():
    r = [r for r in pit.series("c_gold_cot") if r["t"].startswith("2020-12-29")]
    assert r and r[0]["available_at"] >= "2021-01-04", r  # New Year week: real release Mon 4 Jan


def test_meta_files_exist():
    for n in NAMES:
        m = json.load(open(os.path.join(pit.STORE, n + ".meta.json")))
        assert m["rows"] == len(pit.series(n)) and m["rule"]
