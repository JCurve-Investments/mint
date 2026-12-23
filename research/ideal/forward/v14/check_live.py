"""Drives live.py through past days (all before July 2025) with a fake clock and compares it with the research engine. Prints agreement only, no profit.
usage: ENGINE_ROOT=... TRY=3 check_live.py <Binance zip dir> [share]"""
import datetime as real, json, os, sys, tempfile, types
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "split")); sys.path.insert(0, HERE)
import split1 as S, live as L, contextlib, io
V, Z, K = S.V, S.Z, L.K; UTC = real.timezone.utc
p = S.hourly(sys.argv[1]); P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); days = pd.DatetimeIndex(pd.to_datetime(Z.Db.days[k:k + P["rb"].shape[1]]))
pg = 100 * np.cumprod(1 + P["rg"], 1); one = np.ones_like(pg, bool); cfg = {L.NEW: dict(band=.2, cap=.85), L.OLD: dict(band=.1, cap=1.)}
G = {m: V.leg("gold", pg, P["dg"], P["fg"], P["ir"], "A0", gold_spot=True, cash=True, **c) for m, c in cfg.items()}


def btc(h, m):
    q = p[p.index.hour == h]; x = q.values[None]; r = V.leg("btc", x, np.ones_like(x, bool), 0 * x, 0 * x, "A0", **cfg[m]); hold = pd.Series(r[0][0], q.index); ref = q.reindex(p.index).ffill().shift(1)
    return hold, (hold.reindex(p.index).ffill().shift(1).fillna(0) * p.diff() / ref).fillna(0) - pd.Series(r[2][0], q.index).reindex(p.index).fillna(0)


day = lambda s: s.groupby((s.index - pd.Timedelta(seconds=1)).normalize()).sum()
B = {(h, L.NEW): btc(h, L.NEW) for h in S.HOURS} | {(0, L.OLD): btc(0, L.OLD)}
if "share" in sys.argv:                                     # both accounts as live.py keeps them, for the equal-risk share
    ir = pd.Series(P["ir"][0], days); fb = pd.Series(P["fb"][0] * Z.LOW, days); g = {m: pd.Series(V.F.realised("gold", G[m][1], P["dg"])[0], days) for m in cfg}
    hn = sum(B[h, L.NEW][0].reindex(p.index).ffill().resample("D").mean() for h in S.HOURS) / 4; ho = B[0, L.OLD][0]
    new = .5 * (sum(day(B[h, L.NEW][1]) for h in S.HOURS) / 4 - (hn - .75) * fb - .01 / 365) + .5 * g[L.NEW]; old = .5 * (day(B[0, L.OLD][1]) + (1 - ho) * ir) + .5 * g[L.OLD]
    X = pd.DataFrame(dict(new=new, old=old)).loc["2015-10-01":"2025-06-28"].dropna(); s = round(float(X.new.std() / X.old.std()), 3); json.dump(dict(champion_share=s, days=len(X), first=str(X.index[0].date()), last=str(X.index[-1].date()), yearly_volatility={c: round(float(X[c].std() * 365 ** .5), 4) for c in X}), open(f"{HERE}/share.json", "w"), indent=1); print(open(f"{HERE}/share.json").read()); sys.exit()


class Clock(real.datetime):
    t = None
    @classmethod
    def now(cls, tz=None): return cls.t
shim = types.SimpleNamespace(datetime=Clock, date=real.date, timedelta=real.timedelta, timezone=real.timezone, time=real.time); L.dt = K.dt = shim
gold = {d.date(): float(x) for d, x, ok in zip(days, pg[0], P["dg"][0]) if ok}; bars = {t.to_pydatetime().replace(tzinfo=UTC): float(x) for t, x in p.items()}; IR = pd.Series(P["ir"][0], days); FB = pd.Series(P["fb"][0], days); hide = set()


def past_btc(slot, _=0):
    o = {t: x for t, x in bars.items() if slot - real.timedelta(days=300) < t <= slot}
    return o
L.btc_prices = past_btc; L.quote = lambda: (bars[Clock.t.replace(minute=0)],) * 2
L.gold_closes = lambda slot: {d: x for d, x in gold.items() if slot.date() - real.timedelta(days=730) < d < slot.date() and (d, slot.date()) not in hide}
L.funding = lambda d: (float(FB[pd.Timestamp(d)]), 24); L.yahoo = lambda s, r: [(Clock.t.date() - real.timedelta(days=1), 100 * (IR[pd.Timestamp(Clock.t.date()) - pd.Timedelta(days=1)] * 365 + .0025))]


def go(first, n, skip=()):
    d = tempfile.mkdtemp(); _, L.LOG, L.DATA = d, d + "/log", d + "/data"; os.makedirs(L.DATA); L.HERE = d; K.init(L.LOG, dict(candidate=L.NEW, champion=L.OLD, rules_hash="t", start=str(first.date()), first_slot=L.stamp(first), slots_per_day=4)); L.rules_hash = lambda: "t"
    for i in range(n * 4):
        Clock.t = Clock.fromtimestamp((first + i * L.H6).timestamp(), UTC) + real.timedelta(minutes=7)
        if i in skip: continue
        with contextlib.redirect_stdout(io.StringIO()): L.run()
    return K.read(d + "/log/decisions.csv"), K.read(d + "/log/daily.csv"), K.evaluate(d + "/log")


if __name__ == "__main__":
    # 1. weights replayed over all history: same as the engine when the account starts together
    worst = 0; n = 0
    for (h, m), (hold, _) in B.items():
        q = p[p.index.hour == h]; x = list(map(float, q.values)); held, eq, pk = 0., 1., 1.; out = []
        for i in range(len(x)):
            if i: eq *= 1 + held * (x[i] / x[i - 1] - 1); pk = max(pk, eq)
            if i >= 31: held = L.decide("btc", m, x[:i + 1][-300:], held, eq, pk)[2 + 1]
            out.append(held)
        e = np.abs(np.array(out) - hold.values)[320:]; worst = max(worst, e.max()); n += len(e)
    print("Bitcoin weights compared:", n, "largest gap", worst)
    x = list(gold.values()); gs = list(gold); cal = L.calendar(gold); at = {d: (d - gs[0]).days for d in gs}; gd = np.flatnonzero(P["dg"][0])
    for m in cfg:
        H = [0.]; eq = pk = 1.; out = [0.]
        for i in range(1, len(x)):
            if i >= 2: eq *= 1 + out[i - 2] * (x[i] / x[i - 1] - 1); pk = max(pk, eq)
            out.append(L.decide("gold", m, x[:i + 1], out[-1], eq, pk, cal[max(0, at[gs[i]] - 299):at[gs[i]] + 1])[3] if at[gs[i]] >= 199 else 0.)
        e = np.abs(np.array(out) - G[m][0][0][gd])[320:]; print("gold weights compared:", len(e), m, "largest gap", e.max())
    # 2. the whole program, day by day, against an independent recount of the profit
    F0 = real.datetime(2024, 1, 10, 12, tzinfo=UTC); R, D, s = go(F0, 100); T = {}
    for m, books in ((L.NEW, ["btc 00", "btc 06", "btc 12", "btc 18"]), (L.OLD, ["btc 00"])):
        W = {}; a = pd.Series(0., pd.DatetimeIndex([t for t in p.index if t.tz_localize(UTC) >= F0]))
        for b in books:
            r = [z for z in R if (z["model"], z["book"]) == (m, b)]; t = pd.DatetimeIndex([pd.Timestamp(z["decision_utc"]).tz_localize(None) for z in r]); w = pd.Series([float(z["held_weight"]) for z in r], t).reindex(a.index).ffill().fillna(0); px = pd.Series([float(z["price"]) for z in r], t).reindex(a.index).ffill(); c = pd.Series([float(z["cost_actual"]) for z in r], t).reindex(a.index).fillna(0)
            step = (w.shift(1).fillna(0) * p.reindex(a.index).diff() / px.shift(1)).fillna(0); f = day(step) - c.groupby(c.index.normalize()).sum().reindex(day(step).index).fillna(0); W[b] = f; hold = w.groupby(w.index.normalize()).mean()
            lab = w[:1].index[0].normalize(); full = pd.Series(1., hold.index); full[lab] = .5
            ww = w.groupby(w.index.normalize()).sum() / 4; W[b] = W[b] + ((-ww * FB + (.75 * FB - .01 / 365) * full) if m == L.NEW else (full - ww) * IR).reindex(f.index)
        btcs = sum(W.values()) / len(W); r = [z for z in R if (z["model"], z["book"]) == (m, "gold")]; gs = sorted(gold); gg = {}
        for j in range(2, len(gs)):
            q = [z for z in r if z["note"] <= str(gs[j - 2])]; gg[pd.Timestamp(gs[j])] = (float(q[-1]["held_weight"]) if q else 0.) * (gold[gs[j]] / gold[gs[j - 1]] - 1)
        t = pd.DatetimeIndex([pd.Timestamp(z["decision_utc"]).tz_localize(None).normalize() for z in r]); gh = pd.Series([float(z["held_weight"]) for z in r], t).reindex(btcs.index).ffill().fillna(0); full = pd.Series(1., btcs.index); full.iloc[0] = .5
        T[m] = .5 * btcs + .5 * (pd.Series(gg).reindex(btcs.index).fillna(0) - pd.Series([float(z["cost_actual"]) for z in r], t).reindex(btcs.index).fillna(0) + (1 - gh) * IR.reindex(btcs.index) * full)
    for m, c in ((L.NEW, "candidate"), (L.OLD, "champion")): print("daily profit compared:", len(D), m, "largest gap", max(abs(float(r[c]) - T[m][pd.Timestamp(r["day"])]) for r in D), "| days with trades", sum(int(r["trades"]) > 0 for r in D))
    print("status fields", {k_: s[k_] for k_ in ("status", "days", "missing", "missing_days") if k_ in s})
    # 3. nothing after the decision time can matter
    a = go(F0, 12)[0]; cut = F0 + real.timedelta(days=5); keep = dict(bars), dict(gold)
    for t in bars:
        if t > cut: bars[t] *= 3
    for d in gold:
        if d >= cut.date(): gold[d] *= 3
    b = go(F0, 12)[0]; f = lambda R_: [(r["decision_utc"], r["model"], r["book"], r["held_weight"], r["target_weight"]) for r in R_ if K.when(r["decision_utc"]) <= cut]; print("decisions unchanged when the future is changed:", f(a) == f(b), len(f(a))); bars.update(keep[0]); gold.update(keep[1])
    # 4. a missed slot is counted as missing and its day still counts; a late gold close is counted once
    c = go(F0, 12, skip=(9,)); print("missed slot:", c[2]["missing_days"], "days", len(c[1])); full = go(F0, 12); late = real.date(2024, 1, 17); hide.update({(late, late + real.timedelta(days=1))}); g2 = go(F0, 12); hide.clear()
    tot = lambda z: sum(float(r["candidate"]) for r in z[1]); print("late gold close:", [r["note"][:18] for r in g2[1] if r["day"] in ("2024-01-17", "2024-01-18")], "sum with and without", round(tot(g2), 6), round(tot(full), 6))
