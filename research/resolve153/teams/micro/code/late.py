"""OPT-DIR: what would settle it. RBD: Return by Death on the worst ten FALL15 trades. usage: late.py optdir rbd"""
from mc import *
def optdir():
    B = b.B if hasattr(b, "B") else None; z = 2.486; need = res.needed_link(.001, .028, 1); O = dict(needed_link_bitcoin=need, days_to_see={str(l): dict(one_market=float((z / l) ** 2), years=float((z / l) ** 2 / 365)) for l in (round(need, 3), .05, .1, .2)})
    # the idea says reverse on days dealers are long, follow on days they are short: the difference needs both kinds of days
    q = .11; O["days_for_the_difference_with_11_percent_long_days"] = {str(l): float((z / l) ** 2 / (q * (1 - q))) for l in (.1, .2)}; O["years_for_the_difference"] = {k: v / 365 for k, v in O["days_for_the_difference_with_11_percent_long_days"].items()}
    import glob; r = {}
    for A in ("BTC", "ETH"):
        f = glob.glob(f"/tmp/**/gex_{A}.csv", recursive=True)
        if f: g = pd.read_csv(f[0], index_col=0, parse_dates=True); r[A] = dict(days=len(g), long_days=int((g.gex > 0).sum()), first=str(g.index[0])[:10], last=str(g.index[-1])[:10])
    O["days_there_are"] = r; save("OPT-DIR", O)
def rbd():
    """One diagnosis from the worst ten trades: were they market-wide crashes? One fixed correction, tested on all other trades: no purchase when at least five other coins of the set fell the same way in the last 4 hours."""
    E = pd.read_parquet(f"{OUT}/fall15_trades.parquet").sort_values("i").reset_index(drop=True); E["g"] *= 100; i = E.i.values; n = np.searchsorted(i, i, "right") - np.searchsorted(i, i - 16, "left") - 1; E["others"] = n; W = E.nsmallest(10, "g"); R = E.drop(W.index); w = lambda q: (q.i // 672).values; f = lambda q: tstat(q.g - .3, w(q)); save("RBD", dict(worst=[dict(coin=a.s, when=str(pd.Timestamp(int(a.i) * 900, unit="s")), pct=float(a.g), others=int(a.others)) for a in W.itertuples()], median_others_worst=float(W.others.median()), median_others_rest=float(R.others.median()), rest_all=f(R), rest_corrected=f(R[R.others < 5]), rest_left_out=f(R[R.others >= 5])))
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
