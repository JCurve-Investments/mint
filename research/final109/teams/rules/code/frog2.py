"""After looking: does picking today's large shares with hindsight push Q5-FROG down? Made-up share markets, seeds 10,900,600 up. The list keeps the 30% of shares with the highest price at the end."""
from rl import *
import income as I
R = []
for w in range(30):
    g = np.random.default_rng(10900600 + w); n, T_ = 700, 2520; ix = pd.bdate_range("2000-01-03", periods=T_); per = np.repeat(np.arange(T_ // 126 + 1), 126)[:T_]; P = per.max() + 1; slow = g.random((P, n)) < .5; z = g.normal(size=(P, n)); eff = (0., .0002, .0004)[w % 3]
    r = .007 * g.standard_t(5, size=(T_, 1)) + .0154 * g.standard_t(5, size=(T_, n)) + .0003 + slow[per] * z[per] * .001; jd = g.integers(0, 126, (P, n))
    for p in range(P): t = p * 126 + jd[p]; k = t < T_; r[t[k], np.flatnonzero(k)] += (~slow[p] * z[p] * .126)[k]
    lag = np.vstack([np.zeros((1, n)), (slow * z)[:-1]]) + np.vstack([np.zeros((2, n)), (slow * z)[:-2]]); r += eff * lag[per]; c = np.exp(np.cumsum(np.clip(r, -.6, .6), 0)); dead = np.maximum.accumulate(c < .1, 0); full = pd.DataFrame(np.where(np.vstack([np.zeros((1, n), bool), dead[:-1]]), np.nan, c), ix); top = full.loc[:, c[-1] >= np.quantile(c[-1], .7)]; k = lambda X: res.sr(I.frogbook(X, 252, 21, 0.), 252, B=50)["sr"]; R.append((eff, k(full), k(top)))
R = pd.DataFrame(R, columns=["eff", "all_shares", "todays_large"]); O = {str(e): dict(all_shares=float(q.all_shares.mean()), todays_large=float(q.todays_large.mean()), gap=float((q.todays_large - q.all_shares).mean()), gap_se=float((q.todays_large - q.all_shares).std() / len(q) ** .5)) for e, q in R.groupby("eff")}; json.dump(O, open(f"{WD}/frog2.json", "w"), indent=1); print(O)
