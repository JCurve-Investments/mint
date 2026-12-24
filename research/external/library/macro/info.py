"""How much does each forecast source know about the FIRST published value? Uses only forecasts public before the release.
Error against: the last published value (naive) and the mean of the last 12 (naive12), and each other on the same events.
Output: information.csv (one row per source and release), encompassing.csv (does B add to A?)."""
import json, os, re, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import OUT, ROOT
# target: series, transform, consensus column, Cleveland series, Kalshi series
G = {"CPI m/m": ("CPIAUCSL", "pct", "cpi", "cpi_mom", "KXCPI"), "core CPI m/m": ("CPILFESL", "pct", "core", "core_cpi_mom", "KXCPICORE"),
     "core PCE m/m": ("PCEPILFE", "pct", "corepce", "core_pce_mom", "KXPCECORE"), "payrolls (thousand)": ("PAYEMS", "diff", "nfp", None, "KXPAYROLLS"),
     "unemployment rate": ("UNRATE", "lvl", "ur", None, "KXU3"), "jobless claims (thousand)": ("ICSA", "k", "claims", None, "KXJOBLESSCLAIMS"),
     "retail sales m/m": ("RSAFS", "pct", "retail", None, None), "GDP advance": ("A191RL1Q225SBEA", "lvl", "gdp", None, "KXGDP")}


def first(s, how):
    """First published value of each period, with its public time; change against the previous period as known at that moment."""
    d = pit.load(f"{OUT}/alfred_{s}.parquet"); f = d[d.first_print].copy(); v = []
    for r in f.itertuples():
        q = pit.as_of(d[d.event_time < r.event_time].tail(4000), r.available_time_utc) if how in ("pct", "diff") else None
        v.append(np.nan if q is not None and not len(q) else {"pct": lambda: round(100 * (r.value / q.value.iloc[-1] - 1), 1), "diff": lambda: r.value - q.value.iloc[-1], "lvl": lambda: r.value, "k": lambda: r.value / 1e3}[how]())
    f["x"] = v; f["t"] = f.release_time_utc
    return f[["event_time", "t", "x"]].dropna().sort_values("t").drop_duplicates("t", keep="last").reset_index(drop=True)


def last_before(d, f, month=True):
    """Newest forecast for the same period with available time before the release."""
    d = d.sort_values("available_time_utc"); o = []
    for r in f.itertuples():
        q = d[(d.available_time_utc < r.t) & ((d.event_time == r.event_time) if month else True)]
        o.append(q.value.iloc[-1] if len(q) else np.nan)
    return np.array(o)


def kalshi_mean(series, grid, hours=1):
    """Mean implied by the strikes, from the last hourly quotes at least `hours` before the release. Needs 3 or more strikes with a two-sided quote."""
    p = f"{ROOT}/kalshi_{series}.json"
    if not os.path.exists(p):
        return pd.DataFrame(columns=["day", "k", "rel"])
    o = []
    for t, e in json.load(open(p)).items():
        m = [x for x in e["markets"] if x["strike_type"] in ("greater", "greater_or_equal") and x["floor_strike"] is not None and x["c"]]
        if len(m) < 3:
            continue
        rel = min(pit.ts(x["close_time"]) for x in m); day = str(rel.tz_convert("America/New_York").date())
        rel = min(rel, pit.ny([day], "08:30")[0]); S = {}
        for x in m:
            c = [y for y in x["c"] if y[0] <= rel.timestamp() - 3600 * hours + 60 and y[1] is not None and y[2] is not None]
            if c:
                b, a = float(c[-1][1]), float(c[-1][2]); b, a = (b / 100, a / 100) if a > 1 else (b, a)
                if 0 <= a - b <= .25:
                    S[float(x["floor_strike"])] = (a + b) / 2
        if len(S) < 3:
            continue
        k = np.array(sorted(S)); s = np.minimum.accumulate([S[i] for i in k]); h = np.diff(k); h = np.append(h, h[-1])
        if s[0] < .5 or s[-1] > .5:   # the middle of the distribution must lie inside the strikes
            continue
        if grid:                      # value printed in steps of 0.1: above k means at least k + 0.1
            mean = k[0] + (s * h).sum()
        else:
            mid = np.append((k[0] - h[0] / 2), np.append((k[:-1] + k[1:]) / 2, k[-1] + h[-1] / 2)); mean = mid[0] + (s * np.diff(mid)).sum()
        o.append((day, mean, t, len(S)))
    return pd.DataFrame(o, columns=["day", "k", "ticker", "strikes"])


def boot(a, b, n=2000):
    """95% range of the error reduction in percent (rows resampled)."""
    r = np.random.default_rng(0); i = r.integers(0, len(a), (n, len(a))); q = 100 * (1 - np.abs(a)[i].mean(1) / np.abs(b)[i].mean(1))
    return np.percentile(q, [2.5, 97.5])


def main():
    cons = pd.read_parquet(f"{ROOT}/cons.parquet"); cl = pit.load(f"{OUT}/cleveland.parquet"); cl = cl[cl.stamp_quality == "day_only"]; R, E, L = [], [], []
    for g, (s, how, ck, cv, ks) in G.items():
        if not os.path.exists(f"{OUT}/alfred_{s}.parquet"):
            print("missing", s); continue
        f = first(s, how)
        if g == "GDP advance":     # only the advance print: the first for its quarter is that by construction
            f = f[f.t.dt.month.isin([1, 2, 4, 7, 10, 11])]
        f["last"] = f.x.shift(1); f["mean12"] = f.x.shift(1).rolling(12, min_periods=6).mean(); f["day"] = f.t.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
        c = cons[cons.key == ck].set_index("date"); f["consensus FF"] = f.day.map(c.ff); f["consensus TE"] = f.day.map(c.te)
        if cv:
            f["Cleveland"] = last_before(cl[cl.series_id == f"cleveland.{cv}"], f)
        if ks:
            k = kalshi_mean(ks, grid=how in ("pct", "lvl") and g != "GDP advance").drop_duplicates("day").set_index("day")
            f["Kalshi"] = f.day.map(k.k) / (1000 if g.startswith(("payrolls", "jobless")) and len(k) and k.k.abs().median() > 1000 else 1)
        if g == "GDP advance":
            for n in ("GDPNOW", "STLENI"):
                if os.path.exists(f"{OUT}/alfred_{n}.parquet"):
                    f[n] = last_before(pit.load(f"{OUT}/alfred_{n}.parquet"), f)
        src = [x for x in f if x in ("mean12", "consensus FF", "consensus TE", "Cleveland", "Kalshi", "GDPNOW", "STLENI")]
        for a in src:
            for w, z in (("all", f), ("without 2020-21", f[~f.t.dt.year.isin([2020, 2021])])):
                q = z.dropna(subset=[a, "last"]); e, n = q[a] - q.x, q["last"] - q.x
                if len(q) < 5:
                    continue
                lo, hi = boot(e.values, n.values)
                R.append(dict(release=g, source=a, sample=w, events=len(q), first=q.day.min(), last=q.day.max(), mae=e.abs().mean(), mae_last_value=n.abs().mean(), error_cut_pct=100 * (1 - e.abs().mean() / n.abs().mean()), cut_low=lo, cut_high=hi,
                              bits=0.5 * np.log2((n ** 2).mean() / (e ** 2).mean()), mean_error=e.mean()))
        z = f[~f.t.dt.year.isin([2020, 2021])]
        for i, a in enumerate(src):
            for b in src[i + 1:]:
                q = z.dropna(subset=[a, b, "last"])
                if len(q) < 12:
                    continue
                ea, eb = q.x - q[a], q.x - q[b]; d = q[b] - q[a]   # x - A = w (B - A): w is the best weight on B
                w = (d * ea).sum() / (d ** 2).sum(); se = np.sqrt(((ea - w * d) ** 2).mean() / (d ** 2).sum() * len(q) / (len(q) - 1))
                E.append(dict(release=g, A=a, B=b, events=len(q), mae_A=ea.abs().mean(), mae_B=eb.abs().mean(), mae_half_half=((ea + eb) / 2).abs().mean(), weight_on_B=w, weight_error=se, corr_of_errors=np.corrcoef(ea, eb)[0, 1]))
        L.append(f.assign(release=g))
    R = pd.DataFrame(R).round(3); E = pd.DataFrame(E).round(3)
    R.to_csv(f"{HERE}/information.csv", index=False); E.to_csv(f"{HERE}/encompassing.csv", index=False); pd.concat(L).to_parquet(f"{ROOT}/panel.parquet")
    p = f"{ROOT}/kalshi_KXFEDDECISION.json"
    if os.path.exists(p):           # Fed decisions: probability given to what happened, last quote at least an hour before
        o = []
        for t, e in json.load(open(p)).items():
            q = {}
            for m in e["markets"]:
                rel = pd.Timestamp(m["close_time"]).tz_convert("America/New_York").normalize() + pd.Timedelta("14:00:00"); c = [y for y in m["c"] if y[0] <= rel.timestamp() - 3540 and y[1] is not None and y[2] is not None]
                if c:
                    q[m["ticker"]] = ((float(c[-1][1]) + float(c[-1][2])) / 2, m["result"], m["yes_sub_title"])
            tot = sum(v[0] for v in q.values()); w = [v for v in q.values() if v[1] == "yes"]
            if w and tot > 0:
                o.append((t, len(q), w[0][0] / tot, w[0][2], max(q.values())[1] == "yes"))
        o = pd.DataFrame(o, columns=["event", "choices", "prob_of_outcome", "outcome", "favourite_won"]); o.round(3).to_csv(f"{HERE}/fed_decisions.csv", index=False)
        print("Fed decisions", len(o), "favourite right", int(o.favourite_won.sum()), "mean bits lost", round(-np.log2(o.prob_of_outcome.clip(.005)).mean(), 2), o.sort_values("prob_of_outcome").head(4).to_string())
    print(R[R["sample"] != "all"].drop(columns=["sample", "cut_low", "cut_high"]).to_string()); print(E.to_string())


if __name__ == "__main__":
    main()
