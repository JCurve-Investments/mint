"""Can luck fool the stopping rules? Replays real past daily differences with the direction of each 10-day block flipped at random (true gain zero), then adds a known gain.
Needs ENGINE_ROOT and TRY=3. usage: luck_check.py <dir with Binance hourly zips>"""
import json, math, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "split")); sys.path.insert(0, HERE)
import split1 as P, tracker as K
N, DAYS = 4000, 730


def paths(x, seed, flip=True):
    r = np.random.default_rng(seed); m = DAYS // 10 + 1; j = (r.integers(0, len(x) - 10, (N, m))[:, :, None] + np.arange(10)); y = x[j] * (r.choice([-1, 1], (N, m))[:, :, None] if flip else 1); return y.reshape(N, -1)[:, :DAYS]


def reads(y, alpha=.05):
    """First day each path passes or stops, checked every day from day 60, by the rule and by a plain t-test."""
    n = np.arange(1, DAYS + 1); c = y.cumsum(1); m = c / n; s = np.sqrt(np.maximum(((y ** 2).cumsum(1) - n * m ** 2) / np.maximum(n - 1, 1), 1e-18)); r = (-2 * math.log(alpha) + math.log(-2 * math.log(alpha) + 1)) / 365
    h = s * np.sqrt(2 * (n * r + 1) / (n * n * r) * np.log(np.sqrt(n * r + 1) / alpha)); ok = (n >= K.MIN_DAYS) & ((np.abs(y) > 1e-12).cumsum(1) >= K.MIN_DIFF)
    a = (m - h > 0) & ok; b = (m + h < 0) & ok; t = (m > 1.645 * s / np.sqrt(n)) & ok; return a, b, t


def share(z, d): return round(100 * float(z[:, :d].any(1).mean()), 1)


if __name__ == "__main__":
    p = P.hourly(sys.argv[1]); D = pd.DataFrame({h: P.book(p, h)[0] for h in P.HOURS}); D = D.groupby((D.index - pd.Timedelta(seconds=1)).normalize()).sum()[P.TS:P.T1 - pd.Timedelta(days=1)]; one, four = D[0].values, D.mean(axis=1).values
    S = {"small change to version 1 (four parts against one)": .5 * (four - one), "version 1's Bitcoin half against cash": .5 * four}
    if os.path.exists(f"{HERE}/../scale2/out/daily.csv"): q = pd.read_csv(f"{HERE}/../scale2/out/daily.csv", index_col=0); S["scale-in against version 1"] = .5 * (q.options - q.base).values
    R = {}
    for i, (n, x) in enumerate(S.items()):
        y = paths(x, 700 + i); a, b, t = reads(y); sd = 100 * float(x.std()) * 365 ** .5
        R[n] = dict(yearly_noise_points=round(sd, 1), no_real_gain=dict(rule_passes_1y=share(a, 365), rule_stops_1y=share(b, 365), plain_test_checked_daily_passes_1y=share(t, 365)), real_gain={g: dict(pass_1y=share(q_[0], 365), pass_2y=share(q_[0], 730)) for g in (1, 3, 5, 10, 20) for q_ in [reads(y + g / 36500)]}, years_to_prove={g: round((2.5 * sd / g) ** 2, 1) for g in (1, 3, 5, 10)})
    json.dump(R, open(f"{HERE}/luck_check.json", "w"), indent=1); print(json.dumps(R, indent=1))
