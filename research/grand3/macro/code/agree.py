"""Macro clues agree with the trend: size 1.5 when the mean of A1, A2, A3 (signed for this market) is above zero, .5 when below. usage: agree.py first|final [shares]"""
import sys, json
exec(open("c3.py").read().split("O = {}\n")[0])
a, b = ("2000-01-01", "2007-12-31") if mode == "first" else ("2008-01-01", "2025-06-30"); A_ = T[["A1", "A2", "A3"]].astype(float).fillna(0).mean(axis=1); ok = (CAL[T.i] >= a) & (CAL[T.i] <= b); out = {}
out["size 1.5 or .5"] = compare(np.where(A_ > 0, 1.5, np.where(A_ < 0, .5, 1.)), a, b); out["size 1 + mean clue"] = compare(np.clip(1 + 2 * A_, 0, 2), a, b)
for n, s in (("agree", A_ > 0), ("disagree", A_ < 0)):
    q = T[ok & s]; out[n] = dict(trades=len(q), profit_share=round(float(q.profit.mean()), 3), net_R=round(float(q.net.mean()), 4), length=round(float((q.x - q.e).mean()), 2), worst=round(float(q.worst.mean()), 3))
q = T[ok]; m = CAL[q.i].to_period("Q"); d = [(g.net[g.A > 0].mean() - g.net[g.A < 0].mean(), g.length[g.A > 0].mean() - g.length[g.A < 0].mean()) for _, g in q.assign(A=A_[ok]).groupby(m)]; d = np.array([x for x in d if np.isfinite(x).all()])
out["agree less disagree, same quarter (error)"] = dict(net_R=[round(float(d[:, 0].mean()), 4), round(float(d[:, 0].std() / len(d) ** .5), 4)], log_length=[round(float(d[:, 1].mean()), 3), round(float(d[:, 1].std() / len(d) ** .5), 3)])
out["by class, net R agree / disagree"] = {c: [round(float(g.net[A_[g.index] > 0].mean()), 3), round(float(g.net[A_[g.index] < 0].mean()), 3)] for c, g in T[ok].groupby("cls")}
json.dump(out, open(f"../out/agree_{mode}{'_shares' if SH else ''}.json", "w"), indent=1); print(json.dumps(out, indent=0))
