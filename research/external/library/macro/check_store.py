"""Every file in the store passes the schema and as_of never returns a later row. Also writes first_releases.csv (public-domain US data) and store_summary.csv."""
import glob, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from info import G, first
from net import OUT
S = []
for f in sorted(glob.glob(f"{OUT}/*.parquet")):
    d = pit.load(f); r = np.random.default_rng(3)
    for t in d.available_time_utc.iloc[r.integers(0, len(d), 5)]:
        t = min(t, pit.CUT - pd.Timedelta("1s")); o = pit.as_of(d, t, latest_only=False)
        assert (o.available_time_utc <= t).all() and len(o) == (d.available_time_utc <= t).sum()
    S.append(dict(file=os.path.basename(f), rows=len(d), series=d.series_id.nunique(), first_release=d.release_time_utc.min().date(), last_release=d.release_time_utc.max().date(), stamps="; ".join(f"{k} {v}" for k, v in d.stamp_quality.value_counts().items()), sha256=pit.sha(open(f, "rb").read())))
pd.DataFrame(S).to_csv(f"{HERE}/store_summary.csv", index=False); print(len(S), "files pass")
L = []
for g, (s, how, *_) in G.items():
    x = first(s, how); d = pit.load(f"{OUT}/alfred_{s}.parquet"); last = pit.as_of(d, "2025-06-30T23:59Z").set_index("event_time").value; q = last.sort_index(); p = q.shift(1)
    v = {"pct": lambda: (100 * (q / p - 1)).round(1), "diff": lambda: q - p, "lvl": lambda: q, "k": lambda: q / 1e3}[how]()
    v = v[v.index >= ("2024-02-01" if s == "ICSA" else "2019-02-01")]  # later versions are only read 6 years back (claims: 1), older ones mix index bases
    if g == "GDP advance":
        x = x[x.t.dt.month.isin([1, 2, 4, 7, 10, 11])]
    L.append(x.assign(release=g, period=x.event_time.dt.date, first_value=x.x, value_known_june_2025=x.event_time.map(v))[["release", "period", "t", "first_value", "value_known_june_2025"]].rename(columns={"t": "release_time_utc"}))
L = pd.concat(L); L.assign(first_value=L.first_value.round(2), value_known_june_2025=L.value_known_june_2025.round(2)).to_csv(f"{HERE}/first_releases.csv", index=False); print(L.groupby("release").agg(n=("first_value", "size"), first=("release_time_utc", "min"), with_revised=("value_known_june_2025", "count")).to_string())
L["d"] = (L.first_value - L.value_known_june_2025).abs(); print(L.groupby("release").d.mean().round(3).to_dict())
