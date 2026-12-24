"""Tools for the final statuses of FINAL-109. Everything is in points a year for MINT at equal risk."""
import numpy as np
from scipy import stats
PRIOR = (-.7, .8)                       # RESOLVE-153's estimate of the true gains of all 153 ideas (mean, spread)
PRIOR_SR = (-.15, .25)                  # the same as yearly reward for risk of a separate book

def shrink(est, se, prior=PRIOR):
    """Estimate, error and chance of a positive truth after shrinking to the prior."""
    w = prior[1] ** 2 / (prior[1] ** 2 + se ** 2); m = prior[0] + w * (est - prior[0]); s = np.sqrt(w) * se
    return float(m), float(s), float(stats.norm.cdf(m / s))

def pool(items, between=0.):
    """Inverse-variance mean of [(est, se), ...]; `between` = true spread between markets."""
    v = np.array([i[1] ** 2 + between ** 2 for i in items]); x = np.array([i[0] for i in items]); w = 1 / v
    return float((w * x).sum() / w.sum()), float(1 / np.sqrt(w.sum()))

def settle(est, se, years, more_years, prior=PRIOR, tiny=.10):
    """Chance that `more_years` of the same kind of evidence ends in Supported or Rejected (rules 1b, 2a, 2b).
    years: the years behind the present error. Draws the truth from what we now believe."""
    m, s, _ = shrink(est, se, prior); z = np.random.default_rng(109).normal(size=(2, 40000)); truth = m + s * z[0]
    se_new = se * np.sqrt(years / more_years); new = truth + se_new * z[1]
    w = 1 / se ** 2, 1 / se_new ** 2; e = (w[0] * est + w[1] * new) / sum(w); se_all = sum(w) ** -.5
    k = prior[1] ** 2 / (prior[1] ** 2 + se_all ** 2); pm = prior[0] + k * (e - prior[0]); ps = np.sqrt(k) * se_all; c = stats.norm.cdf(pm / ps)
    yes = c >= .95; no = ~yes & ((c <= .05) | (e + 1.645 * se_all <= tiny))
    return dict(supported=float(yes.mean()), rejected=float(no.mean()), settled=float((yes | no).mean()))

def years_to_settle(est, se, years, chance=.5, **k):
    for y in (1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200):
        if settle(est, se, years, y, **k)["settled"] >= chance: return y
    return None

def verdict(est, se, x2=None, confirmed=False, prior=PRIOR, tiny=.10):
    """Rules 1 and 2 only; returns 'supported', 'rejected' or 'open'."""
    c = shrink(est, se, prior)[2]
    if confirmed and c >= .95 and (x2 is None or x2 > 0): return "supported"
    return "rejected" if c <= .05 or est + 1.645 * se <= tiny else "open"
