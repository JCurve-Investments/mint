#!/usr/bin/env python3
"""HYB-D intraday tests H2 (taker-flow imbalance, 4-12 h and daily) and H4 (release-hour variance).
Pre-registration: research/hybrid/quant/PREREG_HYB_D.md (9b9c9e5ed). Data: fetch_binance.py (Binance Vision spot 1m,
cut at 2025-06-30). Run: python3 research/hybrid/quant/intraday.py [h2|h4 ...]
"""
import os, sys, json, math, datetime as dt
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcommon as Q  # noqa: E402
from qcommon import sim, C  # noqa: E402
import daily  # noqa: E402

QDATA = os.environ.get("QDATA", "/home/user/qdata")
RES = {}
T0 = pd.Timestamp("2019-01-01", tz="UTC")


def minutes(sym):
    """Full 1-minute grid from the first bar to 2025-06-30 23:59: close (ffilled), volume, taker-buy volume, missing flag."""
    df = pd.read_parquet(os.path.join(QDATA, f"{sym}_1m.parquet"))
    t0 = df["t"].iloc[0].floor("D")
    grid = pd.date_range(t0, pd.Timestamp("2025-06-30 23:59", tz="UTC"), freq="1min")
    df = df.set_index("t").reindex(grid)
    miss = df["c"].isna().to_numpy()
    c = df["c"].ffill().bfill().to_numpy()
    v = df["v"].fillna(0).to_numpy()
    tb = df["tb"].fillna(0).to_numpy()
    return grid, c, v, tb, miss


# ---------------------------------------------------------------- H2
def same_mix_excess(p, y):
    call = (p > 0.5).astype(float)
    hit = (call == y).astype(float)
    q, u = call.mean(), y.mean()
    return hit - (q * u + (1 - q) * (1 - u)), hit


def h2():
    grid, c, v, tb, miss = minutes("BTCUSDT")
    hrs = pd.DatetimeIndex(grid[::60])
    nh = len(hrs)
    C_h = c[59::60]  # close of each hourly bar (known at bar end = hrs + 1h)
    V_h = v.reshape(nh, 60).sum(1)
    TB_h = tb.reshape(nh, 60).sum(1)
    miss_h = miss.reshape(nh, 60).mean(1)
    cv, ctb = np.r_[0, np.cumsum(V_h)], np.r_[0, np.cumsum(TB_h)]

    def imb_at(k_end, L):
        """Imbalance over hourly bars [k_end-L, k_end) (bars known at time hrs[k_end])."""
        vs = cv[k_end] - cv[k_end - L]
        bs = ctb[k_end] - ctb[k_end - L]
        return np.where(vs > 0, (2 * bs - vs) / np.where(vs > 0, vs, 1), np.nan)

    res, cols_daily = {}, {}
    for H in (4, 8, 12, 24):
        L = H
        ks = np.arange(L + 720, nh - H)
        ks = ks[(hrs[ks].hour % H) == 0] if H < 24 else ks[hrs[ks].hour == 0]
        # rolling 30-day z of the same imbalance (every hour)
        all_k = np.arange(L, nh + 1)
        imb_all = np.full(nh + 1, np.nan)
        imb_all[all_k] = imb_at(all_k, L)
        s = pd.Series(imb_all)
        mu = s.shift(1).rolling(720, min_periods=600).mean().to_numpy()
        sd = s.shift(1).rolling(720, min_periods=600).std().to_numpy()
        z = (imb_all - mu) / sd
        price_T = C_h[ks - 1]  # close at time hrs[k] (end of bar k-1)
        past = price_T / C_h[ks - 1 - H] - 1
        fut = C_h[ks - 1 + H] / price_T - 1
        bad = np.array([miss_h[k - L:k + H].max() > 0.2 for k in ks])
        t = hrs[ks]
        if H == 24:  # daily panel clock: outcome = BTC executed 1-day return (sim.Data, Yahoo close at 00:00 UTC)
            D = sim.Data("btc", start="2014-09-18")
            dmap = {d: i for i, d in enumerate(D.days)}
            di = np.array([dmap.get(x.date(), -1) for x in t])
            fut = np.where(di >= 0, D.ret_exec[np.maximum(di, 0)], np.nan)
            past = np.where(di >= 0, D.ret_known[np.maximum(di, 0)], np.nan)
        y = np.where(np.isfinite(fut) & (fut != 0) & ~bad, (fut > 0).astype(float), np.nan)
        zt = z[ks]
        sdp = pd.Series(np.abs(past)).shift(1).rolling(max(30, 720 // H), min_periods=20).mean().to_numpy()
        Xb = np.c_[past, np.sign(past)]
        Xm = np.c_[Xb, zt, zt * np.abs(past) / sdp]
        n = len(ks)
        avail = np.arange(n) + 1
        mon = [i for i in range(1, n) if t[i].month != t[i - 1].month]
        ready = np.isfinite(Xm).all(1) & ~bad
        frozen_cut = int(np.searchsorted(t, pd.Timestamp("2020-01-01", tz="UTC")))
        P = {}
        for fz in (False, True):
            sfx = "_frozen" if fz else ""
            P["H2_base" + sfx] = Q.walk_logit(Xb, y, ready, mon, avail, frozen_cut=frozen_cut if fz else None)
            P["H2_flow" + sfx] = Q.walk_logit(Xm, y, ready, mon, avail, frozen_cut=frozen_cut if fz else None)
        ev = np.array([x >= pd.Timestamp("2020-01-01", tz="UTC") for x in t])
        out = {}
        for sfx in ("", "_frozen"):
            pb, pm = P["H2_base" + sfx], P["H2_flow" + sfx]
            ok = ev & np.isfinite(pb) & np.isfinite(pm) & np.isfinite(y)
            dl = Q.logloss(pb[ok], y[ok]) - Q.logloss(pm[ok], y[ok])
            blk = 21 if H == 24 else 24 // H
            ex, hit = same_mix_excess(pm[ok], y[ok])
            exb, hitb = same_mix_excess(pb[ok], y[ok])
            # trading report: trade only when expected edge beats 0.18% round trip
            fr = fut[ok]
            eabs = sdp[ok]
            pp = pm[ok]
            edge = (2 * pp - 1) * eabs
            trade = np.abs(edge) > 0.0018
            pnl = np.sign(edge[trade]) * fr[trade] - 0.0018
            out["learning" if not sfx else "frozen"] = dict(
                n=int(ok.sum()), up_share=round(float(y[ok].mean()), 4), logloss_gain=Q.boot(dl, block=blk),
                excess_hit_flow=Q.boot(ex, block=blk), hit_flow=round(float(hit.mean()), 4), hit_base=round(float(hitb.mean()), 4),
                excess_hit_base=round(float(exb.mean()), 5),
                trades=int(trade.sum()), net_bp_per_trade=round(float(pnl.mean() * 1e4), 2) if trade.any() else None)
        # coefficient sign check (last learning fit) for the record
        res[f"H2_{H}h" if H < 24 else "H2d"] = out
        if H == 24:
            cols_daily.update(dict(t=t, P=P, z=zt, imb=imb_all[ks]))
        else:
            cols_daily.setdefault("intraday", {})[H] = dict(t=t, P=P, z=zt)
    # daily-clock file: flow features at 00:00 UTC for 4/8/12/24 h and the H2d model p_up_1
    D = sim.Data("btc", start="2014-09-18")
    n = len(D.days)
    dmap = {x.date(): i for i, x in enumerate(cols_daily["t"])}
    cols = {}
    for m in ("H2_flow", "H2_flow_frozen", "H2_base", "H2_base_frozen"):
        cols[m] = {"p_up_1": np.array([cols_daily["P"][m][dmap[d]] if d in dmap else np.nan for d in D.days])}
    feats = {}
    for H, v in cols_daily["intraday"].items():
        mm = {x: i for i, x in enumerate(v["t"])}
        feats[f"flow_imb_z_{H}h"] = np.array([v["z"][mm[pd.Timestamp(d, tz="UTC")]] if pd.Timestamp(d, tz="UTC") in mm else np.nan for d in D.days])
    feats["flow_imb_z_24h"] = np.array([cols_daily["z"][dmap[d]] if d in dmap else np.nan for d in D.days])
    feats["flow_imb_24h"] = np.array([cols_daily["imb"][dmap[d]] if d in dmap else np.nan for d in D.days])
    cols["H2_features"] = feats
    Q.write_csv(os.path.join(Q.OUT, "h2_flow_btc.csv"), D.days, cols, rows_mask=D.decide)
    # intraday file (one row per decision time per horizon)
    rows = []
    for H, v in cols_daily["intraday"].items():
        for i, x in enumerate(v["t"]):
            if x < pd.Timestamp("2019-02-01", tz="UTC"):
                continue
            rows.append([x.isoformat(), H, v["z"][i]] + [v["P"][m][i] for m in ("H2_flow", "H2_flow_frozen", "H2_base", "H2_base_frozen")])
    pd.DataFrame(rows, columns=["time_utc", "horizon_h", "flow_imb_z", "p_up_flow", "p_up_flow_frozen", "p_up_base", "p_up_base_frozen"]) \
        .round(6).to_csv(os.path.join(Q.OUT, "h2_flow_btc_intraday.csv.gz"), index=False)
    RES["H2_btc"] = res
    return res


# ---------------------------------------------------------------- H4
def release_list():
    return [(pd.Timestamp(t), typ) for t, typ in daily.releases()]


def h4_asset(sym, eval0, eval1, frozen_end, seen0=None):
    grid, c, v, tb, miss = minutes(sym)
    lr = np.r_[0.0, np.diff(np.log(c))]
    lr[miss] = 0.0
    r2 = lr ** 2
    cs = np.r_[0.0, np.cumsum(r2)]
    g0 = grid[0]
    N = len(grid)
    rel = [(t, typ) for t, typ in release_list() if g0 + pd.Timedelta(days=40) <= t < grid[-1] - pd.Timedelta(hours=5)]
    rel_days = {t.date() for t, _ in release_list()}

    def mi(t):
        return int((t - g0) / pd.Timedelta(minutes=1))

    def wsum(s, L=60):
        return cs[s + L] - cs[s] if 0 <= s and s + L <= N else np.nan

    def seasonal(s, L=60, k=20):
        vals, d = [], 1
        while len(vals) < k and d < 60:
            day = (grid[s] - pd.Timedelta(days=d)).date()
            if day.weekday() < 5 and day not in rel_days:
                vals.append(wsum(s - d * 1440, L))
            d += 1
        return np.nanmean(vals) if vals else np.nan

    def build(events):
        rows = []
        for t, typ in events:
            s = mi(t)
            if s - 1470 < 0:
                continue
            rv = wsum(s)
            if miss[s:s + 60].mean() > 0.1 or not rv > 0:
                continue
            se = seasonal(s)
            p24 = wsum(s - 1470, 1440)
            sday = seasonal(s - 1470, 1440)  # seasonal day variance ending at T-30 (for daily event_mult)
            rows.append(dict(t=t, typ=typ, rv=rv, seas=se, p24=p24, seas_day=sday))
        return pd.DataFrame(rows)

    E = build(rel)
    # placebo: for each event, a non-release weekday within +-60 days at the same UTC clock time
    rng = np.random.default_rng(Q.SEED)
    pl = []
    for t, typ in rel:
        for _ in range(50):
            dd = int(rng.integers(-60, 61))
            tt = t + pd.Timedelta(days=dd)
            if dd != 0 and tt.weekday() < 5 and tt.date() not in rel_days and g0 + pd.Timedelta(days=40) <= tt < grid[-1] - pd.Timedelta(hours=5):
                pl.append((tt, typ))
                break
    Pl = build(sorted(pl))

    def fit_predict(df, frozen):
        df = df.sort_values("t").reset_index(drop=True)
        y = np.log(df["rv"].to_numpy())
        xb = np.c_[np.ones(len(df)), np.log(df["seas"]), np.log(df["p24"])]
        dums = np.c_[[(df["typ"] == k).astype(float).to_numpy() for k in ("NFP", "FOMC")]].T
        xm = np.c_[xb, dums]  # intercept = CPI effect relative to the seasonal baseline
        out = {}
        for name, X in (("base", xb), ("model", xm)):
            pred = np.full(len(df), np.nan)
            s2 = np.full(len(df), np.nan)
            if frozen:
                tr = (df["t"] < frozen_end).to_numpy() & np.isfinite(X).all(1)
                if tr.sum() >= 20:
                    b = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
                    res_ = y[tr] - X[tr] @ b
                    sel = ~tr & np.isfinite(X).all(1)
                    pred[sel] = X[sel] @ b
                    s2[sel] = res_.var()
            else:
                for i in range(len(df)):
                    tr = np.arange(len(df)) < i
                    tr &= np.isfinite(X).all(1)
                    if tr.sum() < 20 or not np.isfinite(X[i]).all():
                        continue
                    b = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
                    res_ = y[tr] - X[tr] @ b
                    pred[i] = X[i] @ b
                    s2[i] = res_.var()
            h = np.exp(pred + s2 / 2)
            out[name] = h
        df["h_base"], df["h_model"] = out["base"], out["model"]
        df["qlike_base"] = np.log(df["h_base"]) + df["rv"] / df["h_base"]
        df["qlike_model"] = np.log(df["h_model"]) + df["rv"] / df["h_model"]
        return df

    res = {}
    for fz in (False, True):
        key = "frozen" if fz else "learning"
        df = fit_predict(E.copy(), fz)
        dp = fit_predict(Pl.copy(), fz)
        r = {}
        for lab, a, b in (("primary", eval0, eval1), ("seen_2024_2025", seen0, pd.Timestamp("2025-07-01", tz="UTC"))):
            if a is None:
                continue
            s = (df["t"] >= a) & (df["t"] < b) & df["qlike_model"].notna() & df["qlike_base"].notna()
            sp = (dp["t"] >= a) & (dp["t"] < b) & dp["qlike_model"].notna() & dp["qlike_base"].notna()
            g = (df["qlike_base"] - df["qlike_model"])[s].to_numpy()
            gp = (dp["qlike_base"] - dp["qlike_model"])[sp].to_numpy()
            ratio = (df["rv"] / df["seas"])[s]
            r[lab] = dict(n=int(s.sum()), qlike_gain=Q.boot(g, block=1), placebo_qlike_gain=Q.boot(gp, block=1),
                          median_rv_ratio_by_type={k: round(float(ratio[df["typ"][s] == k].median()), 2) for k in ("CPI", "NFP", "FOMC")})
        res[key] = r
        if not fz:
            E_l = df
        else:
            E_f = df
    # decay profile (2019-2023 or the primary sample): ratio of mean RV in 5-min bins to the seasonal mean, per type
    prof = {}
    for typ in ("CPI", "NFP", "FOMC"):
        sel = [(t, k) for t, k in rel if k == typ and t < (eval1 if eval1 is not None else grid[-1])]
        bins = list(range(-60, 240, 5))
        num, den = np.zeros(len(bins)), np.zeros(len(bins))
        for t, _ in sel:
            s = mi(t)
            for j, b in enumerate(bins):
                x = wsum(s + b, 5)
                sv = seasonal(s + b, 5)
                if np.isfinite(x) and np.isfinite(sv):
                    num[j] += x
                    den[j] += sv
        ratio = num / np.where(den > 0, den, np.nan)
        after = [b for b in bins if b >= 0]
        settle = None
        for j0, b0 in enumerate(bins):
            if b0 < 0:
                continue
            if all(ratio[j] < 1.5 for j in range(j0, len(bins))):
                settle = b0
                break
        prof[typ] = dict(n_events=len(sel), bins_min=bins, ratio=[round(float(x), 2) for x in ratio], settles_below_1p5_from_min=settle)
    res["decay_profile"] = prof
    # descriptive, added after the primary result (not pre-registered, not gated): is release-hour variance above the
    # seasonal baseline at all? mean log(RV / seasonal) on release windows vs placebo windows, evaluation sample
    s = (E["t"] >= eval0) & (E["t"] < eval1)
    sp = (Pl["t"] >= eval0) & (Pl["t"] < eval1)
    lr_e = np.log(E["rv"] / E["seas"])[s].to_numpy()
    lr_p = np.log(Pl["rv"] / Pl["seas"])[sp].to_numpy()
    lr_e, lr_p = lr_e[np.isfinite(lr_e)], lr_p[np.isfinite(lr_p)]
    allv = np.r_[lr_e, lr_p]
    obs = lr_e.mean() - lr_p.mean()
    perm = [rng.permutation(allv) for _ in range(2000)]
    pp = (1 + sum((x[:len(lr_e)].mean() - x[len(lr_e):].mean()) >= obs for x in perm)) / 2001
    res["descriptive_release_vs_placebo"] = dict(n_release=len(lr_e), n_placebo=len(lr_p),
        mean_ratio_release=round(float(np.exp(lr_e.mean())), 2), mean_ratio_placebo=round(float(np.exp(lr_p.mean())), 2), p_perm=pp)
    return res, E_l, E_f


def h4():
    out = {}
    b_res, b_l, b_f = h4_asset("BTCUSDT", pd.Timestamp("2020-01-01", tz="UTC"), pd.Timestamp("2024-01-01", tz="UTC"),
                               pd.Timestamp("2020-01-01", tz="UTC"), seen0=pd.Timestamp("2024-01-01", tz="UTC"))
    out["H4_btc"] = b_res
    g_res, g_l, g_f = h4_asset("PAXGUSDT", pd.Timestamp("2020-08-28", tz="UTC"), pd.Timestamp("2025-07-01", tz="UTC"),
                               pd.Timestamp("2022-09-01", tz="UTC"))
    out["H4_paxg_secondary"] = g_res
    RES.update(out)
    # daily-clock files: event_mult_1h and event_mult for the panel day whose executed window holds the release
    for asset, El, Ef in (("btc", b_l, b_f), ("gold", g_l, g_f)):
        D = Q.D_of("gold_lh" if asset == "gold" else "btc")
        types = daily.event_flags(D)
        idx = Q.dec_index(D)
        pos = {k: m for m, k in enumerate(idx)}
        n = len(D.days)
        cols = {}
        for m, E in (("H4_eventvar", El), ("H4_eventvar_frozen", Ef)):
            m1, md = np.full(n, np.nan), np.full(n, np.nan)
            emap = {}
            for _, r in E.iterrows():
                emap.setdefault(r["t"], r)
            rel_t = sorted(emap)
            for i in idx:
                e = D.exec_idx[i]
                if e < 0 or pos[e] + 1 >= len(idx):
                    continue
                a = daily.close_time("btc" if asset == "btc" else "gold", dt.date.fromisoformat(D.close_date[e]))
                b = daily.close_time("btc" if asset == "btc" else "gold", dt.date.fromisoformat(D.close_date[idx[pos[e] + 1]]))
                inside = [emap[t] for t in rel_t if a < t.to_pydatetime() <= b]
                if not inside:
                    if D.days[i] >= dt.date(2020, 1, 1):
                        m1[i], md[i] = 1.0, 1.0
                    continue
                vals = [(r["h_model"], r["seas"], r["seas_day"]) for r in inside if np.isfinite(r["h_model"])]
                if not vals:
                    continue
                m1[i] = max(h / s for h, s, _ in vals)
                md[i] = 1 + sum(max(h - s, 0) / sd for h, s, sd in vals if sd > 0)
            cols[m] = {"event_mult_1h": m1, "event_mult": md}
        Q.write_csv(os.path.join(Q.OUT, f"h4_eventvar_{asset}.csv"), D.days, cols, rows_mask=D.decide)
    return out


def main(which):
    path = os.path.join(Q.OUT, "intraday_results.json")
    if os.path.exists(path):
        RES.update(json.load(open(path)))
    for h in which:
        print(h, flush=True)
        {"h2": h2, "h4": h4}[h]()
        json.dump(RES, open(path, "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1:] or ["h2", "h4"])
