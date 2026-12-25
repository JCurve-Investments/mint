"""Stage 3: who holds what, what a failure costs, what a freeze costs. Gold priced as the fund, 3% funding. Loss = claim lost x (1 - recovery) + what the hole left behind earns or loses over the next 24 real hours. Recoveries and the broker's shortfall are assumptions."""
import sys, json; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from ledger import *
from s3_check import PF_
def shares(o): 
    z = pd.DataFrame({k: o[k] / o.E for k in ("cx1", "cx2", "d1", "d2", "k1", "k2", "g1", "g2", "bills", "way", "crashpot", "Qnet", "S", "X")}); z["exch"] = z.cx1 + z.d1.clip(lower=0); z["exch_net"] = (z.cx1 + z.d1).clip(lower=0); z["keep"] = z.k1; z["gold"] = z.g1; z["broker"] = z.k1 + z.k2 + z.g1 + z.g2 + z.bills; return z
def stat(x): return [round(100 * float(x.mean()), 1), round(100 * float(x.max()), 1), str(x.idxmax())[:10]]
def freeze(M, x, T, SS, days, kind):
    """account at the end of the freeze against no freeze, in % of what it would have been, from every past day (value of frozen things counted at market: they come back)."""
    n = 24 * days; ok = T + n < len(M["P"]) - 1; T, S0 = T[ok], SS[ok]; base = shock(M, x, T, S0, n)[:, 1]; b1 = np.ones(n + 1)
    if kind == "broker": r = shock(M, x, T, S0, n, blk=b1, noex=2 * b1); y, c = r[:, 1], r[:, 0] >= 0
    elif kind == "gold funds": r = shock(M, x, T, S0, n, noex=4 * b1); y, c = r[:, 1], r[:, 0] >= 0
    elif kind == "both exchanges, contracts stay": r = shock(M, x, T, S0, n, blk=b1, noex=b1); y, c = r[:, 1], r[:, 0] >= 0
    elif kind == "both exchanges, contracts closed": S = S0.copy(); S[:, Q] = 0; S[:, Q + 1] = 0; r = shock(M, x, T, S, n, blk=b1, noex=b1); y, c = r[:, 1], r[:, 0] >= 0
    else:                                   # one exchange: its claim is set to 0 by rule D1, its contract closed, the coins come back at the later price
        S = S0.copy(); cc, dd = S0[:, CE], S0[:, D]; S[:, CE] = 0; S[:, D] = 0; S[:, Q] = 0; S[:, ALIVE] = 0; S[:, FIX] = T + 1; r = shock(M, x, T, S, n); E0 = shock(M, x, T, S0, 1)[:, 5]; y = (r[:, 1] * r[:, 5] + cc * M["P"][T + n] + dd) / E0; c = r[:, 0] >= 0
    d = 100 * (y / base - 1); return dict(mean=round(float(d.mean()), 2), one_in_20=round(float(np.quantile(d, .05)), 1), worst=round(float(d.min()), 1), best=round(float(d.max()), 1), worst_start=str(M["ix"][T[int(d.argmin())]])[:10], closed_pct=round(100 * float(c.mean()), 2))
if __name__ == "__main__":
    M = load("fund"); P = pd.Series(M["P"], M["ix"]); O = {}
    for n, k in PF_.items():
        x = par(**k); o = frame(M, run(M, x)[2]).iloc[1:]["2015-10-01":"2025-06-26"]; z = shares(o); r = (P.shift(-24) / P - 1).reindex(o.index).fillna(0); q = {}
        q["exposure mean, worst, day"] = {"one exchange (of the pair)": stat(z.exch), "both exchanges": stat(2 * z.exch), "one coin fund": stat(z.keep), "both coin funds": stat(2 * z.keep), "one gold fund": stat(z.gold), "both gold funds": stat(2 * z.gold), "T-bills at the broker": stat(z.bills), "all at the one broker": stat(z.broker), "money on the way": stat(z.way), "crash-order dollars, all": stat(z.crashpot), "crash-order dollars, one of three places": stat(z.crashpot / 3), "one exchange that also has all crash dollars": stat(z.exch + z.crashpot), "one exchange that also has a third of them": stat(z.exch + z.crashpot / 3)}
        q["T-bills"] = dict(lowest=round(100 * float(z.bills.min()), 1), lowest_with_way=round(100 * float((z.bills + z.way).min()), 1), hours_under_12_pct=round(100 * float((z.bills < .12 * k.get("k", 1.)).mean()), 1), since2020_lowest=round(100 * float((z.bills + z.way)["2020":].min()), 1))
        # one exchange down: its coins and half of the contract vanish; until rule D1 acts (24 h here) the book is off target by gap
        gap1 = (-z.Qnet / 2 - z.cx1); gap2 = (-z.Qnet - 2 * z.cx1); ck = z.k1 + z.k2; cr = z.crashpot
        EV = {"one exchange": (z.exch, gap1), "both exchanges": (2 * z.exch, gap2), "one coin fund (theft or fraud)": (z.k1, -z.k1), "both coin funds": (ck, -ck), "one gold fund": (z.g1, 0 * r), "both gold funds": (2 * z.g1, 0 * r), "one exchange that also guards both coin funds": (z.exch + ck, gap1 - ck), "both exchanges and both coin funds": (2 * z.exch + ck, gap2 - ck)}
        if cr.max() > 0: EV["all crash-order places"] = (cr, 0 * r); EV["one of three crash-order places"] = (cr / 3, 0 * r); EV["one exchange with a third of the crash dollars"] = (z.exch + cr / 3, gap1); EV["one exchange with all crash dollars"] = (z.exch + cr, gap1); EV["both exchanges and all crash dollars"] = (2 * z.exch + cr, gap2)
        q["loss % of account: [mean, worst] at recovery 0/25/50/75/100"] = {e: {f"{R}%": [round(100 * float((a * (1 - R / 100) - g * r).mean()), 1), round(100 * float((a * (1 - R / 100) - g * r).max()), 1)] for R in (0, 25, 50, 75, 100)} for e, (a, g) in EV.items()}
        q["broker: loss by share missing after insurance (assumption)"] = {f"{s}%": [round(s * float(z.broker.mean()), 1), round(s * float(z.broker.max()), 1)] for s in (0, 1, 2, 5, 10, 25, 50, 100)}
        safe2 = 100 * (z.exch + .125 * (-z.Qnet).clip(lower=0)); q["SAFE2 convention, one exchange"] = [round(float(safe2.mean()), 1), round(float(safe2.max()), 1)]; f25 = 100 * (z.exch + .25 * gap1.clip(lower=0)); q["same 25% fall, without counting the lost coins' fall twice"] = [round(float(f25.mean()), 1), round(float(f25.max()), 1)]
        c2 = z.cx2; E1 = 1 - z.exch; wire = (.24 * k.get("k", 1) * E1 - c2).clip(lower=0); buy = (.375 * k.get("k", 1) * E1 - (z.S - z.cx1)).clip(lower=0); b = z.bills + z.way; q["after one exchange fails: % of hours T-bills cannot pay"] = {"the refill wire (D1)": round(100 * float((wire > b).mean()), 1), "the coin purchase (C4)": round(100 * float((buy > b).mean()), 1), "both the same day": round(100 * float((wire + buy > b).mean()), 1), "both, since 2020": round(100 * float((wire + buy > b)["2020":].mean()), 1), "refill wire, since 2020": round(100 * float((wire > b)["2020":].mean()), 1)}
        debt = (-z.d1).clip(lower=0); q["debt at one exchange, normal history"] = dict(worst=round(100 * float(debt.max()), 1), hours_over_2_5=round(100 * float((debt > .025).mean()), 1), p99=round(100 * float(debt.quantile(.99)), 1))
        T, SS = states(M, x); a = M["ix"][T] >= "2015-10-01"; q["freeze: % against no freeze"] = {kd: {f"{d} days": freeze(M, x, T[a], SS[a], d, kd) for d in (7, 30, 182)} for kd in ("one exchange", "both exchanges, contracts stay", "both exchanges, contracts closed", "broker", "gold funds")}
        O[n] = q; print("=====", n); [print(a, "\n   ", b if not isinstance(b, dict) else "\n    ".join(f"{c}: {d}" for c, d in b.items())) for a, b in q.items()]
    json.dump(O, open("/home/user/mint/research/round4/v2/out/s3.json", "w"), indent=1, default=float)
