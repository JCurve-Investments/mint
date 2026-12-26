"""The limit of learning: bets a year N, strength s (link of a bet's sign rule with its outcome = Sharpe of one bet), K rules to choose from, half-life of the truth. Formula against simulation."""
from pan import *
O = {}; z = 2.49
# 1. time to know one income is alive: years = (z / yearly Sharpe)^2, yearly Sharpe = s root(N)
O["years to prove (one-sided 5%, 80%)"] = {f"{N} independent bets a year": {str(s): float(z ** 2 / (N * s * s)) for s in (.01, .02, .03, .05, .1, .2, .4)} for N in (4, 13, 52, 365, 1000, 5000, 20000)}
# 2. gain of a learner. K rules whose true yearly Sharpe differ with spread t and wander (half-life H years), noise 1 a year each. Steady-state filter error P: P = (-(2a) + sqrt(4a^2+4*2a*t^2))/2 with a = ln2/H (Kalman, observation noise 1)
def filt(t, H): a = np.log(2) / H; q = 2 * a * t * t; return -a + (a * a + q) ** .5                      # d P/dt = -2aP + q - P^2 = 0
def gain(t, H, K, link=0.):
    """expected Sharpe of holding the K rules in proportion to belief, above equal weights of rules with mean zero"""
    m2 = max(t * t - filt(t, H), 0); return (K * m2) ** .5
g = np.random.default_rng(1); T = []
for t in (.1, .3, .5, 1.):
    for H in (1., 3., 10.):
        for K in (4, 20, 100):
            n = 52 * 200; a = .5 ** (1 / 52 / H); M = np.zeros((n, K)); x = g.standard_normal(K) * t
            for i in range(n): x = a * x + (1 - a * a) ** .5 * t * g.standard_normal(K); M[i] = x
            r = M / 52 + g.standard_normal((n, K)) / 52 ** .5; P = t * t; b = np.zeros(K); X = np.zeros(n)
            for i in range(n): X[i] = b @ r[i]; b = a * b; P = a * a * P + (1 - a * a) * t * t; k = P / 52 / (P / 52 ** 2 + 1 / 52); b = b + k * (r[i] - b / 52); P = P * (1 - k / 52)
            T.append((t, H, K, float(gain(t, H, K)), sh(X[520:], 52)))
T = pd.DataFrame(T, columns="spread halflife rules formula simulated".split()); print(T.round(2).to_string()); O["formula against simulation"] = T.values.tolist(); O["fit"] = float(np.corrcoef(T.formula, T.simulated)[0, 1]), float((T.simulated - T.formula).abs().mean())
# 3. what learning must bring for MINT: +1 point at 14.6% swing. An independent added income of Sharpe g beside MINT (.72 planned, 1.69 past): new Sharpe = sqrt(S^2+g^2)
for S, nm in ((.72, "planning"), (1.69, "past")):
    for p in (1, 2, 5): d = p / 14.6; O[f"Sharpe an independent learned income needs for +{p} ({nm})"] = float(((S + d) ** 2 - S * S) ** .5)
# number of independent rules needed for that, spread t, half-life H
for p, g_ in ((1, O["Sharpe an independent learned income needs for +1 (planning)"]), (5, O["Sharpe an independent learned income needs for +5 (planning)"])):
    O[f"independent rules or markets needed for +{p}"] = {f"spread {t}, half-life {H}": float(np.ceil(g_ ** 2 / max(t * t - filt(t, H), 1e-12))) for t in (.1, .2, .3, .5, 1.) for H in (1, 3, 10, 30)}
# MINT today: two markets, spread of settings and markets measured in adapt/ (.06), Bitcoin 13 trades a year
O["MINT today: 2 markets, spread .06 or .3, truth lasting 10 years: Sharpe gained"] = [gain(.06, 10, 2), gain(.3, 10, 2)]
for k, v in O.items():
    if k not in ("formula against simulation",): print(k, clean(v))
save("law", O)
