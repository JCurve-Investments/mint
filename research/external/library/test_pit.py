"""Run: python3 test_pit.py (also works with pytest)."""
import os, sys, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pit


def toy(n=400, seed=1):
    r = np.random.default_rng(seed)
    ev = pd.Timestamp("2015-01-01", tz="UTC") + pd.to_timedelta(r.integers(0, 3000, n), "D")
    rel = ev + pd.to_timedelta(r.integers(1, 20000, n), "min")
    return pit.make(pd.DataFrame(dict(event_time=ev, release_time_utc=rel, value=r.normal(size=n), vintage=[str(i) for i in range(n)],
        available_time_utc=rel + pd.to_timedelta(r.integers(0, 500, n), "min"), series_id=r.choice(["a", "b"], n))),
        unit="x", kind="actual", source="toy", source_url="toy", stamp_quality="exact", sha256="0")


def raises(f, err=ValueError):
    try:
        f()
    except err:
        return True
    raise AssertionError("no error raised")


def test_never_later():
    d = toy()
    for t in pd.date_range("2015-01-01", "2023-06-01", freq="37D", tz="UTC"):
        for lo in (True, False):
            o = pit.as_of(d, t, latest_only=lo)
            assert (o.available_time_utc <= t).all()
        assert len(o) == (d.available_time_utc <= t).sum()


def test_revision():
    d = toy(3)
    d["series_id"] = "a"; d["event_time"] = pit.ts("2020-01-01")
    d["release_time_utc"] = d["available_time_utc"] = pd.to_datetime(["2020-02-01", "2020-03-01", "2020-04-01"], utc=True)
    d["value"] = [1., 2., 3.]
    assert pit.as_of(d, "2020-02-29T23:59Z").value.tolist() == [1.]
    assert pit.as_of(d, "2020-03-01").value.tolist() == [2.]
    assert len(pit.as_of(d, "2020-01-31")) == 0


def test_planted_late_row_is_caught():
    d = toy()
    p = tempfile.mktemp(suffix=".parquet")
    pit.write(d, p); assert len(pit.load(p)) == len(d)
    bad = d.copy(); bad.loc[5, ["release_time_utc", "available_time_utc"]] = pit.ts("2025-07-01")
    raises(lambda: pit.write(bad, p), pit.LateRow)
    pit.write(bad, p, cut=None)
    raises(lambda: pit.load(p), pit.LateRow)
    assert len(pit.load(p, late="drop")) == len(d) - 1
    raises(lambda: pit.as_of(d, "2025-07-01"), pit.LateRow)
    os.remove(p)


def test_bad_rows():
    d = toy()
    b = d.copy(); b.loc[0, "available_time_utc"] = b.release_time_utc[0] - pd.Timedelta("1min"); raises(lambda: pit.check(b))
    raises(lambda: pit.check(pd.concat([d, d[:1]])))
    raises(lambda: pit.check(d.drop(columns="unit")))
    raises(lambda: pit.check(d.assign(kind="guess")))


def test_daylight_saving():
    u = pit.ny(["2024-03-08", "2024-03-12", "2024-11-01", "2024-11-13"], "08:30").dt.strftime("%H:%M").tolist()
    assert u == ["13:30", "12:30", "12:30", "13:30"]


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
