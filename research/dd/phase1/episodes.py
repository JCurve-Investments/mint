"""Phase 1: every fall of 4% or more from a peak, split exactly into the trades and causes that made it."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd"); from dd import *
M = real(); m = mint(M); P = account(M, m, parts=True, start=None); r = P.total; c = rf(M, None); W = M.books; n4 = 4 * M.n; sd6 = np.nan_to_num(btc_vol(M), nan=.04); gs = np.nan_to_num(gold_vol(M), nan=.01)
def trades(w):
    on = w > 0; s = np.flatnonzero(on & ~np.r_[False, on[:-1]]); e = np.flatnonzero(~on & np.r_[False, on[:-1]]); e = np.r_[e, len(w)][:len(s)]; return list(zip(s, e))
# --- every trade, every book
T = []; cause6 = np.full((4, n4), -1); gc = np.full(M.n, -1); age6 = np.zeros((4, n4))
for h in range(4):
    for s, e in trades(W[h]):
        g = W[h][s:e] * M.r6[s:e]; cum = np.cumsum(g); tot = cum[-1]; peak = max(0, cum.max()); days = (e - s) / 4
        k = 0 if tot <= 0 and days <= 10 else 1 if tot <= 0 else 2; cause6[h, s:e] = k; age6[h, s:e] = np.arange(e - s) / 4
        T.append(dict(asset="Bitcoin", book=h * 6, start=str(M.t6[s])[:13], end=str(M.t6[min(e, n4)])[:13], days=days, pnl=100 * tot / 8, peak=100 * peak / 8, kind=["false start", "trend that failed later", "winner"][k], px_move=100 * (M.p6[e] / M.p6[s] - 1), avg=W[h][s:e].mean()))
for s, e in trades(m["wg"]):
    e2 = min(e + 1, M.n); g = P.gold.values[s + 1:e2]; tot = g.sum(); k = 0 if tot <= 0 and e - s <= 10 else 1 if tot <= 0 else 2; gc[s + 1:e2] = k; T.append(dict(asset="Gold", book="", start=str(M.days[s])[:10], end=str(M.days[e2 - 1])[:10], days=e - s, pnl=100 * tot, peak=100 * max(0, g.cumsum().max()), kind=["false start", "trend that failed later", "winner"][k], px_move=100 * (M.pg[e2 - 1] / M.pg[s] - 1), avg=m["wg"][s:e].mean()))
T = pd.DataFrame(T); T.to_csv(f"{HERE}/phase1/trades.csv", index=False, float_format="%.3f")
day = lambda z: np.add.reduceat(z, np.arange(0, n4, 4)); B = {}
for k, nm in enumerate(("Bitcoin false starts", "Bitcoin trends that failed later", "Bitcoin winners giving back")): B[nm] = day(sum(.125 * W[h] * M.r6 * (cause6[h] == k) for h in range(4)))
for k, nm in enumerate(("Gold false starts", "Gold trends that failed later", "Gold winners giving back")): B[nm] = P.gold.values * (gc == k)
B["Trading costs"] = (P.btc_cost + P.gold_cost + P.resets).values; B["Funding, fees and cash interest"] = (P.funding + P.gold_cash).values; B = pd.DataFrame(B, M.days); print("exact split gap", float(np.abs(B.sum(1) - r).max()))
# --- tags, not part of the split
rb = P.rb; z = rb / pd.Series(sd6[::4], M.days); shock = z < -2.5; both = (P.btc < 0) & (P.gold < 0); btcnet = P.btc + P.btc_cost
ex = (P.wb * P.rb.rolling(1).sum() * 0 + P.wb); big = P.wb > P.wb[START:].quantile(.8)
def episodes(x, least):
    e = (1 + x).cumprod(); pk = e.cummax(); u = (e / pk - 1).values; O = []; i = 0; n = len(u)
    while i < n:
        if u[i] < 0:
            j = i
            while j < n and u[j] < 0: j += 1
            q = i + int(np.argmin(u[i:j]))
            if -u[q] >= least: O.append((i, q, j, -u[q]))
            i = j
        else: i += 1
    return O
R = r[START:]; off = M.n - len(R); E = []
for i, q, j, d in sorted(episodes(R, .04), key=lambda t: -t[3]):
    s = slice(i + off, q + 1 + off); b = B.iloc[s].sum() * 100; lt = P.iloc[s]; dd = lt.total; F = M.days
    E.append(dict(fall=100 * d, start=str(F[i + off])[:10], bottom=str(F[q + off])[:10], recovered=str(F[j + off])[:10] if j < len(R) else "not yet", days_down=q - i + 1, days_back=(j - q) if j < len(R) else None, bitcoin_move=100 * (np.prod(1 + lt.rb) - 1), gold_move=100 * (np.prod(1 + lt.rg) - 1), split={k: float(v) for k, v in b.items()}, avg_btc=float(lt.wb.mean()), avg_gold=float(lt.wg.mean()),
        gross_loss_days=100 * float(-dd[dd < 0].sum()), on_shock_days=100 * float(lt.btc[shock.iloc[s]].sum()), on_both_down_days=100 * float((lt.btc + lt.gold)[both.iloc[s]].sum()), worst_day=[str(dd.idxmin())[:10], 100 * float(dd.min())], btc_entries=int(sum(((M.t6[:-1][a] >= F[i + off]) & (M.t6[:-1][a] <= F[q + off])) for h in range(4) for a, _ in trades(W[h])))))
tot = pd.DataFrame([e["split"] for e in E]); print(tot.sum().round(1).to_string()); print(len(E))
for e in E: print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in e.items() if k != "split"}, {k: round(v, 1) for k, v in e["split"].items()})
Ty = T[T.start >= "2015-10"]; s = Ty.groupby(["asset", "kind"]).agg(n=("pnl", "size"), total=("pnl", "sum"), avg=("pnl", "mean"), worst=("pnl", "min"), days=("days", "mean"), peak=("peak", "sum")); print(s.round(2)); full_ = B[START:].sum() * 100 / (len(R) / 365); print("points a year\n", full_.round(2))
json.dump(clean(dict(episodes=E, per_year=full_.to_dict(), total_in_falls=tot.sum().to_dict(), trades=[dict(asset=i[0], kind=i[1], **v) for i, v in s.to_dict("index").items()])), open(f"{HERE}/phase1/episodes.json", "w"), indent=1)
B.to_parquet(f"{RAW}/dd/split.parquet"); P.to_parquet(f"{RAW}/dd/parts.parquet")
