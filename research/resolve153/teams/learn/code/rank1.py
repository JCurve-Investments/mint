"""RANK-1: the pooled judge used to rank shares inside a country. Frozen rule, reserve 4 opened once; reserve 1 shown as after looking."""
from lib import *
dev = panel("dev"); A, c = moments(dev, 5.); W = pooled(A, c, "monthly"); s0 = T0("2005-01-05"); O = {}
def rank_z(p, F):
    H = np.full(F.shape, np.nan); X = pd.DataFrame(F)
    for u in np.unique(p["g"]): j = p["g"] == u; a = X.loc[:, j]; H[:, j] = a.sub(a.mean(axis=1), axis=0).div(a.std(axis=1), axis=0).where(a.notna().sum(axis=1) >= 8).values
    return H
slow = lambda H, k=4: np.where(np.isfinite(H), pd.DataFrame(H).rolling(k, min_periods=1).mean().values, np.nan)
for nm, p in (("reserve4", panel("new4")), ("reserve1_after_looking", groups()["shares"])):
    F = apply(p, W); H = rank_z(p, F); Z = slow(H); r = {}; bk = lambda cm, z=Z, q=p: book(q, z, cm)[s0:]
    yr_ = p["y"] - pd.DataFrame(p["y"]).T.groupby(p["g"]).transform("mean").T.values; r["link"] = link(H, yr_, start=s0)
    for n, cm in (("gross", 0.), ("net", 1.), ("doubled", 2.), ("cost_.20%", 4.)): r[n] = alone(bk(cm))
    y = WED[s0:].year; r["net_2005_14"], r["net_2015_25"] = alone(bk(1.)[y < 2015]), alone(bk(1.)[y >= 2015]); r["weekly_turnover_version"] = alone(bk(1., H)); r["hold_8_weeks"] = alone(bk(1., slow(H, 8))); r["hold_13_weeks"] = alone(bk(1., slow(H, 13)))
    v = np.maximum(p["v"], .004); w = np.nan_to_num(np.clip(Z, -2.5, 2.5) * .10 / 252 ** .5 / v).clip(-1.5, 1.5); r["turnover_a_year"] = float(52 * np.abs(np.diff(w, axis=0, prepend=0))[s0:].sum() / np.abs(w)[s0:].sum())
    # survivorship: 1% of names a year fail (-70%), all on shares fallen more than 30% in a year; and no buying of such shares at all
    L = np.log(daily("new4" if nm == "reserve4" else "new")["P"]).ffill(limit=5)[list(p["m"])]; dn = ((L - L.shift(252)) < np.log(.7)).reindex(WED, method="ffill", tolerance=5 * D).values; n = np.maximum((p["live"]).sum(1), 1); fallen = np.maximum((dn & p["live"]).sum(1), 1); hit = np.where(dn & p["live"], (.01 / 52 * n / fallen)[:, None] * -.70, 0.); act = np.maximum((p["live"] & np.isfinite(Z)).sum(1), 1); x = bk(1.) + ((w * hit).sum(1) / act)[s0:]; r["with_failures_charged"] = alone(x); r["fallen_share_of_names"] = float((dn & p["live"])[s0:].sum() / p["live"][s0:].sum()); r["not_buying_fallen"] = alone(bk(1., np.where(dn & (Z > 0), 0., Z)))
    r["long_side"], r["short_side"] = alone(bk(1., np.where(np.isfinite(Z), np.maximum(Z, 0), np.nan)) - book(p, np.where(np.isfinite(Z), np.maximum(Z, 0).mean() * 0 + np.nanmean(np.maximum(Z, 0)), np.nan), 0.)[s0:]), alone(bk(1., np.where(np.isfinite(Z), np.minimum(Z, 0), np.nan)) + book(p, np.where(np.isfinite(Z), np.nanmean(np.maximum(-Z, 0)), np.nan), 0.)[s0:])
    r["by_country"] = {u: round(alone(book(sub(p, p["g"] == u), Z[:, p["g"] == u])[s0:])["sr"], 2) for u in np.unique(p["g"])}
    x = bk(1.); r["vol_a_year_of_the_unit_book"] = float(np.nanstd(x) * 52 ** .5); print("\n", nm, {k: (f"{q['sr']:.2f} ({q['se']:.2f}) p {q['p']:.4f}" if isinstance(q, dict) and "sr" in q else sl(q) if k == "link" else q) for k, q in r.items()}); O[nm] = r
    if nm == "reserve4":     # MINT with it, separate book at 20% of risk, weekly results booked on the Thursday they end
        f = lambda cm: pd.Series(np.nan_to_num(bk(cm)), WED[s0:] + 8 * D).reindex(pd.date_range(WED[s0], END - D)).fillna(0); j = res.judge(f(0.), f(1.), f(2.)); j["account"].to_frame("r").to_parquet(f"{W_}/out/rank1_account.parquet"); r["mint"] = {k: q for k, q in j.items() if k != "account"}; print("MINT", {k: j[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "gross_pp", "capital_share", "own", "link_with_mint", "worth_if_perfectly_sized", "by_market")})
save("rank1", O)
