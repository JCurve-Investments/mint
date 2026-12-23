"""Checks on SPLIT-1 after the score: rule rewritten from scratch as a plain loop, a one-hour delay in trading, two halves. Descriptive."""
import sys, os; Z0 = sys.argv[1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import split1 as S, numpy as np, pandas as pd, zipfile, glob, csv, io, json
def raw():
    z0 = 1502928000; d = {x[0] + 3600: float(x[4]) for x in json.load(open(f"{S.HERE}/../filter/data/cb.json")) if x[0] < z0}
    for f in glob.glob(f"{Z0}/BTCUSDT-1h-*.zip"):
        z = zipfile.ZipFile(f)
        for x in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if x[0].isdigit():
                t = int(x[0]) // (10 ** 6 if len(x[0]) > 14 else 1000)
                if z0 <= t < 1751328000: d[t + 3600] = float(x[4])
    return pd.Series(d).sort_index()
R = raw(); R.index = pd.to_datetime(R.index, unit="s"); H = R.reindex(pd.date_range("2015-07-21", "2025-07-01", freq="1h")).ffill()
def one(h, delay):
    """hourly loop: decide on the close at hour h, fill at the close `delay` hours later; dollars, not daily weights"""
    q = H[H.index.hour == h]; px = q.values; lam = .5 ** (1 / 20); v = None; w = 0.; eq = pk = 1.; last = None; W = {}
    for i, p in enumerate(px):
        if last is not None:
            r = p / last - 1; eq *= 1 + w * r; pk = max(pk, eq); v = r * r if v is None else lam * v + (1 - lam) * r * r
        last = p; sig = i >= 30 and p > px[i - 30]
        if v:
            t = min((sig * min(.4 / (v * 365) ** .5, 1)) * (.5 if eq < .85 * pk else 1), .85); o = w
            if abs(t - w) > .2 or (t == 0 and w > 0): w = t
            if w != o: W[q.index[i] + pd.Timedelta(hours=delay)] = (w, abs(w - o) * (.0008 + .02 * v ** .5))
    w = pd.Series({k: a for k, (a, _) in W.items()}).reindex(H.index).ffill().fillna(0); c = pd.Series({k: b for k, (_, b) in W.items()}).reindex(H.index).fillna(0); ref = H[H.index.hour == (h + delay) % 24].reindex(H.index).ffill().shift(1)
    x = (w.shift(1) * H.diff() / ref).fillna(0) - c - w.shift(1).fillna(0) * .03 / 8760; return x.groupby((x.index - pd.Timedelta(seconds=1)).normalize()).sum()["2015-10-01":"2025-06-30"]
for delay in (0, 1):
    D = pd.concat([one(h, delay) for h in S.HOURS], axis=1); a, s = D.iloc[:, 0], D.mean(axis=1); g = lambda i: (round(float(S.gain(a[i].values, s[i].values)), 2), round(100 * float(S.sharpe(s[i].values) - np.mean([S.sharpe(D[i].values[:, j]) for j in range(4)])) * float(np.mean([D[i].values[:, j].std() for j in range(4)])) * S.ann, 2))
    print("delay", delay, "h | (gain over 00:00, gain over average hour) all", g(a.index == a.index), "2015-20", g(a.index < "2020-09-01"), "2020-25", g(a.index >= "2020-09-01"), "sharpe", [round(float(S.sharpe(D.values[:, j])), 2) for j in range(4)], round(float(S.sharpe(s.values)), 2))
