"""Checks before launch, on days before July 2025 only. usage: check.py   (needs the research price files; prints PASS or FAIL lines)"""
import datetime as dt, json, os, re, subprocess, sys, tempfile
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, f"{ME}/../news_vol"]
import report as R, seed as SD
from nv import *
ok = lambda n, b, x="": print("PASS" if b else "FAIL", n, x); near = lambda a, b: float(np.max(np.abs(np.asarray(a, float) / np.asarray(b, float) - 1)))
frozen_seed = json.load(open(f"{ME}/seed.json"))
# 1. daily variance and return from hourly prices
h = hours("BTC").c["2025-03-01":"2025-06-30 23:00"]; mine = R.hourly_to_days({t.to_pydatetime().replace(tzinfo=dt.timezone.utc): float(v) for t, v in h.items()}); D = {"btc": daily("BTC"), "gold": daily("GOLD")}
k = [d for d in mine if pd.Timestamp(d) > pd.Timestamp("2025-03-01")]; ref = D["btc"].loc[[pd.Timestamp(d) + pd.Timedelta(days=1) for d in k]]; ok("Bitcoin daily variance", near([mine[d][0] for d in k], ref.v_1) < 1e-9, len(k))
g = pd.read_csv(f"{OUTN}/gld.csv", index_col=0, parse_dates=True); g = g[~g.index.duplicated()]["2025-01-01":"2025-06-30"]; m = R.bars_to_days([(t.date(), r.open, r.high, r.low, r.close, r.adj) for t, r in g.iterrows()], dt.date(2025, 7, 1)); ok("gold daily variance", near([v[0] for v in m.values()], D["gold"].v_1.loc[[pd.Timestamp(d) for d in m]]) < 1e-9, len(m))
# 2. the whole program walked over 150 old days, against a separate recount with pandas
CUT, LAST = pd.Timestamp("2025-01-31"), dt.date(2025, 6, 29); base = {}; full = {}; Z = {}
for a in D:
    d = D[a]; X = feats(d); f = {"MINT today": ewma(d), "three-day": d.v_1.ewm(halflife=3, min_periods=30).mean(), "improved": pd.Series(lin(X.values, np.array(frozen_seed["assets"][a]["weights"])), d.index)}; full[a] = pd.DataFrame({n: level(v, d.rv) for n, v in f.items()}) ** .5; base[a] = pd.DataFrame(f)
    for n in f: z = d.ret / full[a][n]; z.index = d.index if a == "btc" else d.index.to_series().shift(-1).values; Z[a, n] = z[z.index.notna()]
dayof = lambda a: D[a].index if a == "btc" else pd.DatetimeIndex(D[a].index.to_series().shift(-1).values); Pz = pd.DataFrame(Z).dropna(); S = dict(assets={}, pairs={n: Pz.xs(n, axis=1, level=1)[["btc", "gold"]][:CUT][-500:].values.tolist() for n in R.MEASURES})
for a in D: S["assets"][a] = dict(weights=frozen_seed["assets"][a]["weights"], ratios={n: (D[a].rv / base[a][n]).set_axis(dayof(a)).dropna()[:CUT][-250:].tolist() for n in R.MEASURES})
all_ = {a: {(t - pd.Timedelta(days=1) if a == "btc" else t).date(): (float(r.v_1), float(r.r_1)) for t, r in D[a].iterrows()} for a in D}
def walk(tamper=None):
    with tempfile.TemporaryDirectory() as t:
        R.LOG = t; json.dump(dict(first_day="2025-02-01"), open(f"{t}/launch.json", "w")); out = {}; day = dt.date(2025, 2, 1)
        while day <= LAST:
            live = {a: {d: v for d, v in all_[a].items() if day - dt.timedelta(days=150) <= d < day} for a in all_}; tr = R.truths(live); Q = R.scored(tr); mint = {a: float(base[a]["MINT today"][:pd.Timestamp(day) if a == "btc" else pd.Timestamp(day) - pd.Timedelta(days=1)].iloc[-1]) ** .5 for a in all_}
            F, P = R.forecast(day, live, mint, Q, S); R.append("forecasts", [dict(day=str(day), logged_utc="", rules_hash="", asset=a, measure=n, newest_input="", raw=f"{f:.12g}", level=l, sd=f"{s:.12g}") for (a, n), (f, l, s) in F.items()]); out[day] = (F, P); day += dt.timedelta(days=1)
        return out
W = walk(); e = []; pz = []
for day, (F, P) in W.items():
    for a in D:
        i = D[a].index[D[a].index <= pd.Timestamp(day) - pd.Timedelta(days=0 if a == "btc" else 1)][-1]; e += [abs(F[a, n][2] / full[a][n][i] - 1) for n in R.MEASURES]
    n = "improved"; q = Pz.xs(n, axis=1, level=1)[["btc", "gold"]][:pd.Timestamp(day) - pd.Timedelta(days=1)][-500:].values; pz.append(np.abs(np.array(P[n]) - q).max())
ok("150-day walk: size of a normal day", max(e) < 2e-3, f"largest gap {max(e):.1e}"); ok("150-day walk: loss shapes", max(pz) < 2e-2, f"largest gap {max(pz):.1e}")
# 3. later prices cannot change an earlier number
mid = dt.date(2025, 5, 1); keep = {a: dict(v) for a, v in all_.items()}
for a in all_: all_[a] = {d: ((v[0] * 9, v[1] * 3) if d >= mid else v) for d, v in all_[a].items()}
W2 = walk(); ok("tripled later moves change nothing before", all(W[d][0] == W2[d][0] and W[d][1] == W2[d][1] for d in W if d <= mid) and W[LAST][0] != W2[LAST][0]); all_ = keep
# 4. loss limits: how often they were passed in the walk, one Bitcoin-gold half and half account
days = [d for d in W if d in all_["gold"]]; r = [.5 * all_["btc"][d][1] + .5 * all_["gold"][d][1] for d in days]
for n in R.MEASURES: L = [R.limits(W[d][1][n], .5 * W[d][0]["btc", n][2], .5 * W[d][0]["gold", n][2]) for d in days]; print("    shown", n, "passed 1-in-20:", sum(x < -l[0] for x, l in zip(r, L)), "1-in-100:", sum(x < -l[1] for x, l in zip(r, L)), "of", len(days))
# 5. nothing that trades reads this folder
git = lambda *q: subprocess.run(["git", "-C", os.path.abspath(f"{ME}/../../.."), *q], capture_output=True, text=True).stdout; B = [b for b in git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").split() if not b.endswith("HEAD")]; hit = [x for b in B for x in git("grep", "-lE", r"risk_report|FWD-RISK", b, "--", "*.py", "*.yml", "*.js").split() if "resurrect/risk_report/" not in x]; ok("the search works (it finds this folder's own files)", "report.py" in git("grep", "-lE", "FWD-RISK", "HEAD", "--", "*.py")); ok(f"no program on {len(B)} branches reads the risk report", not hit, hit)
code = open(f"{ME}/report.py").read(); ok("report.py has no write to git, no other folder", not re.search(r'"(push|commit|add|checkout)"', code) and set(re.findall(r'open\(f"\{(\w+)\}', code)) <= {"HERE", "LOG"})
