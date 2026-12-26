"""The adaptive shadow's mind: small, reversible lessons about Best MINT's own trades. Pure code, no files, no clock.

A LESSON is one sentence: "in situation S, hold LESS (half) or MORE (1.15 times) of the asset". Situations are the five in
core.CONDITIONS, so there are nine lessons per asset and no way to invent others. The state of a lesson:
  watching  -> evidence is collected, nothing is changed
  on trial  -> chosen on past experience; from the next day it changes the SHADOW's size, in proportion to the evidence
  confirmed -> its own trial days, and only those, prove it at a planned look
  reversed  -> undone, because it cannot be proven after its last look, or because the trial days or all days speak against it; not tried again for 250 sessions

Equal risk. Holding more always earns more in a good market. That is not a lesson. So the evidence for every lesson is its gain LESS what
the same change of risk would have earned anywhere: x - A x g, where g is the book's own gain and A = sum(g) / sum(g squared) so far.
This is the change of the book's Sharpe ratio to first order. "Always hold less" is different: it asks if the strategy
died. health() answers that from the book's own gains, the lesson starts at a chance of 80% and ends under 50%, and it goes before others.

Timing. Row j is the asset's move from close j-1 to close j. The size for row j uses closes and finished rows up to j-2 only.
"""
import copy, math

ACTIONS = {"less": .5, "more": 1.15}
CONDS = ("stormy", "young", "weak", "losing", "always")
MENU = [(c, a) for c in CONDS for a in ACTIONS if (c, a) != ("always", "more")]     # "always hold more" is a bigger MINT, not a lesson
RULES = dict(prior=.02,             # a lesson is worth 0, give or take 2 points a year of the asset's own book, before any evidence
             start=.80,             # chance of being useful needed to begin a trial
             stop=.20,              # the trial's own days say so: undo
             loss=.02,              # the trial has cost 2% of the asset's book: undo
             keep=.90,              # share of the profit of the best tenth of trades that must survive
             alive={365: .052, 252: .035},   # reward per held day in units of its swing while the trend is alive (Sharpe 1.0 Bitcoin, 0.55 gold)
             dies=10., revives=5.,  # a living strategy dies once in 10 years, a dead one returns within 5
             doubt=.50, dead=.80,   # chance of being dead: word "in doubt", and "always hold less" begins / ends
             min_trial=60,          # sessions on which the trial really acted, before its own evidence may undo it (the 2% loss limit works at once)
             min_days=100, min_trades=10, wait=250, step=.25, looks=(250, 500, 750), alpha=.05)


def phi(x): return .5 * math.erfc(-x / math.sqrt(2))


def chance(n, s, q, ppy, prior):
    """Chance that the lesson's true yearly gain is above zero, and its expected gain, from n days with sum s and sum of squares q."""
    if n < 2 or q <= 0: return .5, 0.
    years = n / ppy
    est, var = s / years, q / years ** 2                 # mean taken as zero under the null: cautious for daily returns
    k = prior ** 2 / (prior ** 2 + var)
    return phi(est * math.sqrt(k / var)), est * k


def belief(S, L):
    p, e = chance(L["n"], L["s"], L["q"], S["ppy"], S["rules"]["prior"])
    return (S["dead"], e) if L["always"] else (p, e)


def health(S, g):
    """Chance that the trend has stopped paying in this asset, after one more held day with gain g. A two-state filter: alive or paying nothing."""
    R, y = S["rules"], S["ppy"]
    a = R["alive"][y] if y in R["alive"] else R["alive"][str(y)]
    S["var"] = g * g if S["var"] is None else .994 * S["var"] + .006 * g * g
    if S["held"] < 60: return
    z = max(-5., min(5., g / math.sqrt(S["var"] + 1e-12)))
    p = S["dead"] + (1 - S["dead"]) / (R["dies"] * y) - S["dead"] / (R["revives"] * y)
    like = math.exp(z * a - a * a / 2)
    S["dead"] = p / (p + (1 - p) * like)


def word(S): return "probably dead" if S["dead"] >= S["rules"]["dead"] else "in doubt" if S["dead"] >= S["rules"]["doubt"] else "healthy"


def trial_belief(S, L):
    """The same from the trial's days alone; a few quiet days may not look more certain than the lesson's usual day."""
    q = max(L["tq"], L["ta"] * L["q"] / max(L["acts"], 1))
    return chance(L["tn"], L["ts"], q, S["ppy"], S["rules"]["prior"])[0]


def strength(p): return min(1., max(0., round((2 * p - 1) * 4) / 4))


def new(ppy, rules=RULES):
    L = {f"{c}/{a}": dict(state="watching", always=c == "always", n=0, acts=0, trades=0, s=0., q=0., tn=0, ta=0, ts=0., tq=0., tg=0., barred=0, since=None, last_trade=-1, looks=0) for c, a in MENU}
    return dict(ppy=ppy, rules=dict(rules), row=0, lessons=L, active=None, size=1., trials=0, trade=0, was=0., this=0., gains=[], cut={k: [] for k in L},
                cur={k: 0. for k in L}, G=0., G2=0., held=0, dead=.1, var=None, journal=[])


def kept(S, k):
    """Share of the profit of the best tenth of finished trades (at least three) that survives the lesson at full strength."""
    g = S["gains"]
    top = sorted(range(len(g)), key=lambda i: -g[i])[:max(3, round(.1 * len(g)))]
    won = sum(g[i] for i in top if g[i] > 0)
    return 1 + sum(S["cut"][k][i] for i in top if g[i] > 0) / won if won > 0 else 0.


def learn(S, date, gain, weight, finance, unit_cost, cond, prev_cond, real=True):
    """One finished row. gain: what the frozen book made on the price after its own costs. weight: what it held. finance: yearly-to-row
    cost of holding one unit instead of cash. cond: situations known when that row's size was fixed; prev_cond: those of the row before.
    real=False: the row only moves the clock (its outcome must not teach)."""
    R = S["rules"]
    S["row"] += 1
    if weight > 0 and S["was"] == 0:
        S["trade"] += 1; S["this"] = 0.
        for k in S["cur"]: S["cur"][k] = 0.
    if weight == 0 and S["was"] > 0 and real:
        S["gains"].append(S["this"])
        for k in S["cur"]: S["cut"][k].append(S["cur"][k])
    g = gain - weight * finance
    if real: S["this"] += gain
    A = max(S["G"], 0.) / S["G2"] if S["held"] >= 100 else 0.
    for (c, a) in MENU:
        k, m = f"{c}/{a}", ACTIONS[a] - 1
        L = S["lessons"][k]
        now, before = bool(cond[c]) and weight > 0, bool(prev_cond[c]) and S["was"] > 0
        x = m * (gain - weight * finance) * now - abs(m) * unit_cost * abs(weight * now - S["was"] * before)
        if S["was"] == 0 or weight == 0: x = m * (gain - weight * finance) * now       # the frozen trade itself opens or closes: its cost is inside gain
        if not real: continue
        S["cur"][k] += x
        e = x if c == "always" else x - A * x * g
        L["n"] += 1
        if weight > 0 or x:
            L["s"] += e; L["q"] += e * e
            if now:
                L["acts"] += 1
                if L["last_trade"] != S["trade"]: L["trades"] += 1; L["last_trade"] = S["trade"]
        if k == S["active"]:
            L["tn"] += 1; L["ta"] += now; L["ts"] += e; L["tq"] += e * e; L["tg"] += x * (S["size"] - 1) / m
    if real and weight > 0: S["G"] += g; S["G2"] += g * g; S["held"] += 1; health(S, g)
    S["was"] = weight
    review(S, date)


def note(S, date, k, what, why):
    L, R = S["lessons"][k], S["rules"]
    p, e = belief(S, L)
    S["journal"].append(dict(date=date, lesson=k, event=what, why=why, chance=round(p, 3), expected_points=round(100 * e, 2), days=round(L["n"]), acted=L["acts"], trades=L["trades"],
                             trial_days=L["tn"], trial_gain=round(100 * L["tg"], 3), best_trades_kept=round(kept(S, k), 3), size=S["size"]))


def review(S, date):
    """Decides on lessons, after every finished row. Only the shadow's size can change."""
    R, k = S["rules"], S["active"]
    if k:
        L = S["lessons"][k]
        p, t, full = belief(S, L)[0], trial_belief(S, L), ACTIONS[k.split("/")[1]] - 1
        if L["always"]: why = "the trend pays again" if p < R["doubt"] else None
        else: why = "its own trial days speak against it" if t <= R["stop"] and L["ta"] >= R["min_trial"] else "the trial cost too much" if L["tg"] <= -R["loss"] else \
            "all days together no longer support it" if p < .5 else "three looks without proof" if L["tn"] > R["looks"][-1] and L["state"] != "confirmed" else None
        if why:
            L.update(state="reversed", barred=S["row"] + (0 if L["always"] else R["wait"])); S["active"] = None; S["size"] = 1.
            note(S, date, k, "reversed", why); L.update(tn=0, ta=0, ts=0., tq=0., tg=0., looks=0)
        else:
            have = (S["size"] - 1) / full
            if abs(2 * p - 1 - have) > .8 * R["step"]:    # changes only when the evidence has clearly moved: no flicker
                S["size"] = 1 + full * strength(p); note(S, date, k, "strength changed", "more or less evidence")
            if L["tn"] in R["looks"] and L["looks"] < len(R["looks"]):
                L["looks"] += 1
                z = L["ts"] / math.sqrt(L["tq"]) if L["tq"] > 0 else 0.
                if 1 - phi(z) < R["alpha"] / len(R["looks"]) / (L["nth"] * (L["nth"] + 1)) and L["state"] != "confirmed":
                    L["state"] = "confirmed"; note(S, date, k, "confirmed", f"look {L['looks']} on trial days only")
    if S["active"] != "always/less":
        best = None
        for (c, a) in MENU:
            j = f"{c}/{a}"; L = S["lessons"][j]
            if S["active"] and c != "always": continue    # one lesson at a time, but a dying strategy comes first
            if L["always"]:
                if S["dead"] >= R["dead"]: best = (2, j)
                continue
            if L["barred"] > S["row"] or L["acts"] < R["min_days"] or L["trades"] < R["min_trades"]: continue
            p = belief(S, L)[0]
            if p >= R["start"] and kept(S, j) >= R["keep"] and (best is None or p > best[0]): best = (p, j)
        if best:
            j = best[1]; p = belief(S, S["lessons"][j])[0]
            if S["active"]:
                S["size"] = 1.; S["lessons"][S["active"]].update(state="watching"); note(S, date, S["active"], "set aside", "the strategy itself is in doubt")
            S["active"] = j; S["trials"] += 1
            S["lessons"][j].update(state="on trial", since=date, nth=S["trials"], tn=0, ta=0, ts=0., tq=0., tg=0., looks=0)
            S["size"] = 1 + (ACTIONS[j.split("/")[1]] - 1) * strength(p)
            note(S, date, j, "trial begins", "past experience")


def size(S, cond):
    """Multiplier for the row whose situations are `cond`."""
    return S["size"] if S["active"] and cond[S["active"].split("/")[0]] else 1.


def shadow_gain(m, was_m, gain, weight, was_w, finance, unit_cost):
    """Shadow less frozen for one row, when the shadow holds m times the frozen weight. Opening and closing scale with the size."""
    if weight == 0 or was_w == 0: return (m - 1) * (gain - weight * finance) if weight else (was_m - 1) * gain
    return (m - 1) * (gain - weight * finance) - abs(m - was_m) * weight * unit_cost


def new_days_only(S):
    """At the launch: a lesson found in the past may go on, but its trial starts again. Only new days can confirm or undo it."""
    if S["active"]: S["lessons"][S["active"]].update(tn=0, ta=0, ts=0., tq=0., tg=0., looks=0, state="on trial")


def copy_of(S): return copy.deepcopy(S)
