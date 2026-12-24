"""Look-ahead check of every stream, cost pieces, and what a stream would need. Results in results/_checks.json."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd/teams/portfolio")
from run import *
import cands as C
M = real(); O = {}; cut = pd.Timestamp("2022-06-15"); i = M.days.get_loc(cut)
def same(a, b): a, b = np.asarray(a, float), np.asarray(b, float); return float(np.abs(a - b).max())
# market candidates: change every price after 15 June 2022, compare all days before
rng = np.random.default_rng(5); p6, pg, fu = M.p6.copy(), M.pg.copy(), real("actual").fund.copy(); p6[4 * i + 1:] *= np.exp(np.cumsum(rng.normal(0, .03, len(p6) - 4 * i - 1))); pg[i + 1:] *= np.exp(np.cumsum(rng.normal(0, .01, len(pg) - i - 1))); fu2 = fu.copy(); fu2[i:] = -fu2[i:] * 3
A = make(M.p6, M.t6, M.pg, M.dec, M.ir, fu, "real"); B = make(p6, M.t6, pg, M.dec, M.ir, fu2, "real")
for k, f in CANDS.items(): a, b = f(A), f(B); O["future_leak_" + k] = max(same(a["wb"][:4 * i], b["wb"][:4 * i]), same(a["wg"][:i], b["wg"][:i]), same((a.get("extra") if a.get("extra") is not None else np.zeros(M.n))[:i], (b.get("extra") if b.get("extra") is not None else np.zeros(M.n))[:i]))
# streams from outside data: change returns after the date
R0 = world().copy(); ref = trend_book(M)["extra"]; W2 = R0.copy(); W2.loc[W2.index > cut] = rng.normal(0, .02, W2.loc[W2.index > cut].shape); C.world = lambda: W2; book.cache_clear(); O["future_leak_TREND-BOOK"] = same(trend_book(M)["extra"][:i + 1], ref[:i + 1]); C.world = lambda: R0; book.cache_clear()
ref = haven(M)["extra"]; o_csv, o_read = C.csv, pd.read_csv
def bad(s): s = s.copy(); q = s.index > cut; s[q] = s[q] * np.exp(np.cumsum(rng.normal(0, .03, q.sum()))); return s
C.csv = lambda t: bad(o_csv(t)); O["future_leak_HAVEN-TREND"] = same(haven(M)["extra"][:i + 1], ref[:i + 1]); C.csv = o_csv
ref = income(M)["extra"]; sv = {n: saved(n) for n in BUNDLE}; C.saved = lambda n: sv[n].where(sv[n].index <= cut, -sv[n] * 2); O["future_leak_INCOME-BUNDLE (sizing only)"] = same(income(M)["extra"][:i + 1], ref[:i + 1]); C.saved = saved
# made-up market runs and time
import time; T = make(M.p6[2000:2000 + 4 * 1500 + 1], M.t6[2000:2000 + 4 * 1500 + 1], M.pg[500:2000], M.dec[500:2000], M.ir[500:2000], .03, "made")
for k, f in CANDS.items(): t = time.time(); d = f(T); assert np.isfinite(d["wb"]).all() and np.isfinite(d.get("extra") if d.get("extra") is not None else 0.).all(); f(M); O["seconds_" + k] = round(time.time() - t, 2)
O["trend_book_free_of_costs"] = alone(book(cm=0.)[0], "2015-10"); O["trend_book_costs_points_a_year_at_own_size"] = 36500 * float((book(cm=0.)[0] - book()[0])["2015-10":].mean())
b = account(M, mint(M)); c = rf(M); N = {}
for tgt in (.03, .06):
    for s in (0., .2, .3, .5, .8):
        G = []
        for sd in range(12): z = np.random.default_rng(100 + sd).normal(size=len(b)); z = (z - z.mean()) / z.std(); x = z * tgt / 365 ** .5 + s * tgt / 365; G.append(fair(b + x, b, c, B=300)["rpf_gain"])
        N[f"volatility {tgt:.0%}, reward for risk {s}"] = [float(np.mean(G)), float(np.std(G))]
O["what_an_unrelated_stream_must_earn"] = N; json.dump(clean(O), open(f"{TEAM}/results/_checks.json", "w"), indent=1); print(json.dumps(clean(O), indent=1))
