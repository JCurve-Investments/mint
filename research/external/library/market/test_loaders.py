"""Planted-error tests, no network. Run: python3 test_loaders.py (also works with pytest)."""
import io, os, sys, zipfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loaders as L
from loaders import pit, BadData


def raises(f, err=BadData):
    try: f()
    except err: return
    raise AssertionError("planted error was not caught")


def raw_metrics(day="2024-03-12"):
    r = np.random.default_rng(1); t = pd.date_range(day, periods=288, freq="5min"); w = lambda m: np.exp(np.cumsum(r.normal(0, .002, 288))) * m
    return pd.DataFrame(dict(create_time=t.strftime("%Y-%m-%d %H:%M:%S"), symbol="BTCUSDT", sum_open_interest=w(8e4), sum_open_interest_value=w(5e9), count_toptrader_long_short_ratio=w(1.6),
                             sum_toptrader_long_short_ratio=w(1.5), count_long_short_ratio=w(1.3), sum_taker_long_short_vol_ratio=w(1.)))


def test_metrics():
    a = raw_metrics(); good = L.clean_metrics(a, "2024-03-12"); assert len(good) == 288
    d = L.clean_metrics(pd.concat([a, a[:50]]), "2024-03-12"); assert len(d) == 288 and d.attrs["dup"] == 50          # exact copies removed and counted
    s = L.clean_metrics(a.sample(frac=1, random_state=2), "2024-03-12"); assert (s.t.values == good.t.values).all() and np.allclose(s.sum_open_interest, good.sum_open_interest)
    b = a[:1].copy(); b["sum_open_interest"] *= 1.01; raises(lambda: L.clean_metrics(pd.concat([a, b]), "2024-03-12"))   # same time, other value
    b = a.copy(); b.loc[200, "create_time"] = "2024-03-14 00:00:00"; raises(lambda: L.clean_metrics(b, "2024-03-12"))   # late row
    b = a.copy(); b.loc[150:, "sum_open_interest"] /= 1000; raises(lambda: L.clean_metrics(b, "2024-03-12"))            # coins to thousands of coins


def test_minutes():
    t = pd.date_range("2025-01-01", periods=1440, freq="min"); ms = t.values.astype("datetime64[ms]").astype("int64"); r = np.random.default_rng(3); c = 9e4 * np.exp(np.cumsum(r.normal(0, 5e-4, 1440)))
    f = lambda x, c=c: pd.DataFrame({0: x, 1: c, 2: c, 3: c, 4: c, 5: 1.}); D = pit.ts("2025-01-01")
    assert (L.clean_minutes(f(ms), D).t.values == L.clean_minutes(f(ms * 1000), D).t.values).all()                    # milliseconds and microseconds agree
    x = ms.copy(); x[700:] *= 1000; raises(lambda: L.clean_minutes(f(x), D))                                          # unit change inside a file
    raises(lambda: L.clean_minutes(f(ms // 1000), D))                                                                 # seconds
    y = c.copy(); y[700:] /= 100; raises(lambda: L.clean_minutes(f(ms, y), D))                                        # price in another unit
    raises(lambda: L.minutes(["2025-06-30T23:00Z"]), pit.LateRow)                                                     # window reaching the locked period


def cot_raw():
    e = pd.date_range("2024-01-02", periods=40, freq="7D"); c = [L.cot_rule(x) + pd.Timedelta("47s") for x in e]
    return pd.DataFrame({":created_at": [str(x) for x in c], "report_date_as_yyyy_mm_dd": e.strftime("%Y-%m-%dT00:00:00.000"), "open_interest_all": 25000 + np.arange(40)})


def test_cot():
    a = cot_raw(); F = ["open_interest_all"]; g = L.clean_cot(a, F, "x", "u", "h"); assert len(g) == 40 and (g.stamp_quality == "exact").all()
    assert len(pit.as_of(g, "2024-01-05T20:29Z")) == 0 and len(pit.as_of(g, "2024-01-05T20:31Z")) == 1                # Tuesday's count is unknown until Friday 15:30 New York
    assert len(L.clean_cot(pd.concat([a, a[:3]]), F, "x", "u", "h")) == 40
    b = a.copy(); b.loc[5, ":created_at"] = b.report_date_as_yyyy_mm_dd[5]; raises(lambda: L.clean_cot(b, F, "x", "u", "h"))   # published the day it describes
    b = a.copy(); b["open_interest_all"] = b.open_interest_all.astype(float); b.loc[20:, "open_interest_all"] *= 100; raises(lambda: L.clean_cot(b, F, "x", "u", "h"))
    R = {"2018-12-18": "2018-12-21", "2018-12-24": "2019-02-01", "2019-03-05": "2019-03-08", "2013-10-01": "2013-10-25", "2024-06-18": "2024-06-24", "2025-01-07": "2025-01-13", "2023-07-03": "2023-07-07"}
    for k, v in R.items(): assert f"{L.cot_rule(k).tz_convert('America/New_York'):%Y-%m-%d %H:%M}" == v + " 15:30", k


def test_gld():
    d = pd.bdate_range("2024-01-02", periods=60); oz = 28e6 + np.arange(60) * 1e4
    a = pd.DataFrame({"Date": d.strftime("%d-%b-%Y"), "Total Ounces of Gold in the Trust": oz, "Tonnes of Gold": oz / 32150.7, "Total Net Asset Value in the Trust": oz * 2000}); f = lambda x: L.clean_gld(x, "u", "h")
    assert len(f(a)) == 120 and len(f(pd.concat([a, a[:4]]))) == 120
    h = a.copy(); h["Total Ounces of Gold in the Trust"] = h["Total Ounces of Gold in the Trust"].astype(object); h.loc[9, "Total Ounces of Gold in the Trust"] = "HOLIDAY"; assert len(f(h)) == 118
    b = a.copy(); b.loc[30:, "Total Ounces of Gold in the Trust"] /= 32150.7; raises(lambda: f(b))                    # ounces to tonnes
    b = a.copy(); b.loc[59, "Date"] = "02-Jul-2025"; assert f(b).event_time.max() < pit.CUT                            # locked row dropped


def test_funding_and_book():
    t = pd.date_range("2024-01-01", periods=90, freq="8h", tz="UTC"); r = np.full(90, 1e-4)
    assert len(L.fund_rows("x", t, r, "u", 8)) == 90 and len(L.fund_rows("x", t.append(t[:2]), np.append(r, r[:2]), "u", 8)) == 90
    raises(lambda: L.fund_rows("x", t, r * 10000, "u", 8))                                                            # fraction to hundredths of a percent
    raises(lambda: L.fund_rows("x", t.append(t[:1]), np.append(r, 2e-4), "u", 8))
    g = L.fund_rows("x", t, r, "u", 8); assert (g.available_time_utc == g.event_time + pd.Timedelta("8h")).all()
    raises(lambda: L.unit_ok(np.r_[np.full(12, 3e7), np.full(12, 4e2)], 1e2, 1e11, 50))                                # dollars to coins


def test_archive_time():
    w, q = L.archive_time("2024-03-13", "2024-03-13T07:10:00Z", 33); assert q == "exact" and w == pit.ts("2024-03-13T07:10Z")
    w, q = L.archive_time("2021-03-13", "2026-03-18T12:30:00Z", 33); assert q == "inferred" and w == pit.ts("2021-03-14T09:00Z")


def test_checksum():
    b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); z.writestr("a.csv", "t,v\n1,2\n"); z.close(); b = b.getvalue(); old = L.get
    try:
        L.get = lambda u, **k: (pit.sha(b) + "  a.zip").encode() if u.endswith("CHECKSUM") else b; assert len(L.bzip("a.zip")[0]) == 1
        L.get = lambda u, **k: b"00  a.zip" if u.endswith("CHECKSUM") else b; raises(lambda: L.bzip("a.zip"))
    finally: L.get = old


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("ok", k)
