"""COST, REFINE-1: "same bets, cheaper". Paper research, data to 30 June 2025.
    import costlib as k;  r = k.cheaper(M, wb, wg, "best")     # daily returns of the whole account (Series), like dd.account
M is a dd.py market, wb the Bitcoin holding on the 6-hour grid (share of the Bitcoin half), wg the gold holding by day (share of the gold half), exactly as dd.account takes them. The function never changes them.
variant: a name in VARIANTS or a dict of settings laid over DEFAULT. extra (optional): daily return of the whole account from anything else.
One ledger in money: coins S, perpetual P (signed), gold G, cash. Trades, drift, funding, interest and idle margin are booked in 6-hour steps."""
import numpy as np, pandas as pd
from numba import njit
from dd import btc_vol, gold_vol
VENUE = {  # one side, taker, entry level: perpetual fee, coin fee
 "recorded": (.0005, 0.), "binance": (.0005, .0010), "deribit": (.00035, .0005), "kraken40": (.0005, .0040), "kraken80": (.0005, .0080), "broker": (.0005, .0018)}
DEFAULT = dict(design="A", venue="recorded", upkeep=None, reset=0., cal=0, edge=False, gold_side=.0032, gold_vol_slip=.02, gold_fee=.004, margin=1/3, pair_margin=.125, pair_band=.0375, switch=(.10, 7), coins_outside=False, pair=None, mult=1.)
VARIANTS = {
 "recorded": dict(),                                                         # MINT as recorded: the bench within .1 point a year
 "pair_real": dict(venue="binance"),                                         # same, the pair's own trades charged instead of 1% a year
 "resets": dict(reset=.02), "gold": dict(gold_side=.0005, gold_vol_slip=0., gold_fee=.001),
 "coins": dict(design="B", venue="binance"), "contracts": dict(design="C"),
 "switch": dict(design="DC", venue="binance"),
 "planned": dict(design="DC", venue="binance", reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001),   # the combination planned before results
 "best": dict(design="A", venue="binance", pair_margin=.025, reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001),   # pair with its coins as collateral, reset zone, cheap gold fund: chosen after part 1
 "best_outside": dict(design="A", venue="binance", reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001, coins_outside=True),   # same, coins in own custody, only the cash margin on the exchange
 "best_kraken": dict(design="A", venue="kraken40", pair_margin=.025, reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001),
 "simple": dict(design="C", reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001),                     # no pair: contracts for the trend, T-bills behind, 6% of the account on an exchange
 "coins_tbills": dict(design="B", venue="binance", reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001),
 "broker": dict(design="B", venue="broker", reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001),      # coins at a US broker + T-bills
 "sure": dict(reset=.02, gold_side=.0005, gold_vol_slip=0., gold_fee=.001)}      # only the two savings that need no exchange: gold fund and reset zone
def switch(M, enter=.10, days=7):
    """Frozen rule of FWD-RESERVE: on when the funding of the last 7 complete days is above 10% a year and above T-bills, off when below T-bills. Known at 00:00."""
    f = pd.Series(M.fund).rolling(days).mean().shift(1).values; t = np.r_[0, np.maximum(M.ir[:-1] * 365 + .0025, 0)]; o = np.zeros(M.n); on = 0
    for i in range(M.n):
        if np.isfinite(f[i]): on = 1 if (f[i] > enter and f[i] > t[i]) else (0 if f[i] < t[i] else on)
        o[i] = on
    return o
@njit(cache=True)
def _run(r6, wb, cs, pairon, wg, rg, dec, ir, f6, sb, sg, days_cal, upkeep, reset, edge, fp, fs, gside, gvs, gfee, mg, pband, mult, extra, pmg):
    n = len(wg); E = E0 = 1.; S = P = G = 0.; out = np.zeros((n, 14)); pc = -1.; pw = -1.; pg = 0.
    for i in range(4 * n):
        d = i // 4; c = 0.
        if i % 4 == 0: E0 = E
        # --- Bitcoin orders at the mark
        X = S + P; Xt = .5 * wb[i] * E; dX = 0.
        if wb[i] != pw: dX = Xt - X
        elif i % 4 == 0 and days_cal[d] and abs(X - Xt) > reset * E: dX = Xt - X if not edge else Xt - X - np.sign(Xt - X) * reset * E
        own = cs[i] == wb[i] and not pairon[d]                   # coins ARE the trend
        St = .5 * cs[i] * E; dS = 0.
        if own: dS = dX
        elif cs[i] != pc or abs(S - St) > pband * E or upkeep >= 0: dS = St - S
        if own and cs[i] != pc and pc >= 0 and wb[i] == pw and i % 4 == 0 and abs(P) > 1e-12: dS = P + dX    # leaving the pair: contracts become coins
        if own and abs(P) > 1e-12: dS = P + dX
        dP = dX - dS; m = min(abs(dS), abs(dP)) if dS * dP < 0 else 0.
        c = abs(dX) * (.0003 + .02 * sb[i]) + abs(dP if upkeep < 0 else dX) * fp + abs(dS) * fs * (upkeep < 0) + m * .0002 * (upkeep < 0); c *= mult
        S += dS; P += dP; E -= c; out[d, 1] += c / E0; out[d, 2] += (abs(dX) + 0.) / E0; out[d, 3] += m / E0; pc = cs[i]; pw = wb[i]
        # --- the six hours
        idle = E - S - G; marg = pmg * E if pairon[d] else mg * abs(P); el = idle - marg; it = (el * ir[d] / 4) if el > 0 else el * (ir[d] + .015 / 365) / 4
        x = (S + P) * r6[i]; fu = -P * f6[i]; up = .5 * E * upkeep / 1460 if upkeep > 0 else 0.
        g = 0.; gf = G * gfee / 1460
        if i % 4 == 3: g = G * rg[d]
        out[d, 4] += x / E0; out[d, 5] += fu / E0; out[d, 6] += it / E0; out[d, 7] += g / E0; out[d, 8] -= (up + gf) / E0
        out[d, 9] = max(out[d, 9], (abs(S) + marg) / E); out[d, 10] = marg / E; out[d, 11] = S / E; out[d, 12] = P / E
        S *= 1 + r6[i]; P *= 1 + r6[i]; G += g; E += x + fu + it + g - up - gf
        if i % 4 == 3:
            E += extra[d] * E0; Gt = .5 * wg[d] * E; dG = 0.
            if wg[d] != pg: dG = Gt - G
            elif dec[d] and days_cal[d] and abs(G - Gt) > reset * E: dG = Gt - G if not edge else Gt - G - np.sign(Gt - G) * reset * E
            cg = abs(dG) * (gside + gvs * sg[d]) * mult; G += dG; E -= cg; out[d, 1] += 0; out[d, 13] += cg / E0; pg = wg[d]; out[d, 0] = E / E0 - 1
    return out
COLS = ["total", "btc_cost", "btc_traded", "pair_traded", "btc", "funding", "interest", "gold", "fees", "exchange", "margin", "coins", "perp", "gold_cost"]
def ledger(M, wb, wg, variant="best", extra=None, f6=None):
    v = VARIANTS[variant] if isinstance(variant, str) else variant; o = DEFAULT | v; fp, fs = VENUE[o["venue"]] if isinstance(o["venue"], str) else o["venue"]
    wb = np.nan_to_num(np.asarray(wb, float)); wg = np.nan_to_num(np.asarray(wg, float)); D = o["design"]; up = o["upkeep"]
    if up is None: up = .01 if (D == "A" and o["venue"] == "recorded") else -1.
    on = np.ones(M.n) if D == "A" else np.zeros(M.n) if D in "BC" else (switch(M, *o["switch"]) if o["pair"] is None else np.asarray(o["pair"], float)); o6 = np.repeat(on, 4) > 0
    off = wb if D in ("B", "DB") else np.zeros_like(wb); cs = np.where(o6, np.maximum(.75, wb) if D == "E" else .75, off)
    cal = np.ones(M.n, bool) if not o["cal"] else (M.days.dayofweek == 0) if o["cal"] == 7 else (M.days.day == 1)
    f = np.repeat(M.fund, 4) / 1460 if f6 is None else f6; rg = np.r_[0., M.pg[1:] / M.pg[:-1] - 1]; x = np.zeros(M.n) if extra is None else np.nan_to_num(np.asarray(extra, float))
    a = _run(M.r6, wb, cs, on > 0, wg, rg, M.dec, np.maximum(M.ir, 0), f, np.nan_to_num(btc_vol(M), nan=.04), np.nan_to_num(gold_vol(M), nan=.01), np.asarray(cal), up, float(o["reset"]), bool(o["edge"]), fp, fs, o["gold_side"], o["gold_vol_slip"], o["gold_fee"], o["margin"], o["pair_band"], float(o["mult"]), x, float(o["pair_margin"]))
    L = pd.DataFrame(a, M.days, COLS)
    if o["coins_outside"]: L["exchange"] = L.margin
    return L
def cheaper(M, wb, wg, variant="best", start="2015-10-01", end=None, extra=None):
    """Daily returns of the whole account with the same holdings wb, wg, run the cheaper way."""
    return ledger(M, wb, wg, variant, extra).total[start:end]
