#!/usr/bin/env python3
"""HYB-D daily-clock tests H1 (crowding -> crash probability), H3 (announcement-day premium), H6 (regime-conditioned
sizing). Pre-registration: research/hybrid/quant/PREREG_HYB_D.md (9b9c9e5ed). Development data only.

Run: python3 research/hybrid/quant/daily.py [h1|h3|h6 ...] -> out/*.csv + out/daily_results.json
"""
import os, sys, json, math, datetime as dt
from zoneinfo import ZoneInfo
from statistics import NormalDist
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcommon as Q  # noqa: E402
from qcommon import sim, pit  # noqa: E402
import u3  # noqa: E402

NY = ZoneInfo("America/New_York")
ND = NormalDist()
RES = {}


def iso_date(s):
    return dt.date.fromisoformat(s[:10])


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def vol_forecast(D, frozen=False):
    """Nominated V3-VOL model: BTC V2 range-HAR (frozen twin = OLS fitted to 2019), gold EWMA20 (no parameters)."""
    if D.asset == "btc":
        v = u3.range_har_panel(D, frozen=frozen)
        e = sim.ewvol(D.ret_known, 20, D.cfg["ppy"])
        return np.where(np.isfinite(v), v, e)
    return sim.ewvol(D.ret_known, 20, D.cfg["ppy"])


def trailing_ret(D, k):
    """Return over the last k known closes, at each panel day."""
    idx = Q.dec_index(D)
    out = np.full(len(D.days), np.nan)
    last = -1
    for i in range(len(D.days)):
        if D.decide[i]:
            last = np.searchsorted(idx, i)
        if last >= k:
            out[i] = D.px[idx[last]] / D.px[idx[last - k]] - 1
    return out


# ---------------------------------------------------------------- H1 features
def btc_crowding(D):
    days = D.days
    n = len(days)
    # funding: daily sum of the 3 settlements per UTC date; a date's sum is known at the next 00:00 UTC
    fsum = {}
    for r in pit.series("b_btc_funding_8h_v"):
        d = iso_date(r["t"])
        if d > Q.HOLD:
            continue
        fsum.setdefault(d, []).append(float(r["funding_rate_8h"]))
    fd = {d: sum(v) for d, v in fsum.items() if len(v) == 3}
    f_daily = np.array([fd.get(d - dt.timedelta(days=1), np.nan) for d in days])  # known at panel day d
    f7 = np.full(n, np.nan)
    fz = np.full(n, np.nan)
    for i in range(n):
        w7 = f_daily[max(0, i - 6):i + 1]
        w90 = f_daily[max(0, i - 89):i + 1]
        if np.isfinite(w7).sum() >= 5:
            f7[i] = np.nanmean(w7) * 365
        if np.isfinite(w90).sum() >= 60 and np.nanstd(w90) > 0:
            fz[i] = (np.nanmean(w7) - np.nanmean(w90)) / np.nanstd(w90)
    _, oi = pit.panel(["b_btc_oi_1d"], field={"b_btc_oi_1d": "open_interest"}, start=days[0].isoformat(), end=days[-1].isoformat())
    _, ls = pit.panel(["b_btc_oi_1d"], field={"b_btc_oi_1d": "global_ls_ratio"}, start=days[0].isoformat(), end=days[-1].isoformat())
    oi = np.array([np.nan if v is None else v for v in oi["b_btc_oi_1d"]], float)
    ls = np.array([np.nan if v is None else v for v in ls["b_btc_oi_1d"]], float)
    oi7 = np.full(n, np.nan)
    oi7[7:] = np.log(oi[7:] / oi[:-7])
    lsz = np.full(n, np.nan)
    for i in range(n):
        w = ls[max(0, i - 89):i + 1]
        if np.isfinite(w).sum() >= 60 and np.nanstd(w) > 0:
            lsz[i] = (ls[i] - np.nanmean(w)) / np.nanstd(w)
    return {"funding_7d": f7, "funding_z90": fz, "oi_chg_7d": oi7, "ls_ratio_z90": lsz}


def gold_crowding(D):
    rows = []
    for r in pit.series("c_gold_cot"):
        if iso_date(r["t"]) > Q.HOLD:
            continue
        try:
            l, s, oi = float(r["mm_long"]), float(r["mm_short"]), float(r["open_interest"])
        except (TypeError, ValueError, KeyError):
            continue
        if oi > 0:
            rows.append((ts(r["available_at"]), (l - s) / oi))
    rows.sort()
    vals = np.array([v for _, v in rows])
    pct = np.full(len(vals), np.nan)
    chg = np.full(len(vals), np.nan)
    for k in range(len(vals)):
        if k >= 52:
            w = vals[max(0, k - 155):k + 1]
            pct[k] = (w < vals[k]).mean() + 0.5 * (w == vals[k]).mean()
        if k >= 4:
            chg[k] = vals[k] - vals[k - 4]
    n = len(D.days)
    out = {"mm_net": np.full(n, np.nan), "mm_pct156": np.full(n, np.nan), "mm_chg4w": np.full(n, np.nan)}
    j = -1
    for i, d in enumerate(D.days):
        t0 = dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc)
        while j + 1 < len(rows) and rows[j + 1][0] <= t0:
            j += 1
        if j >= 0:
            out["mm_net"][i], out["mm_pct156"][i], out["mm_chg4w"][i] = vals[j], pct[j], chg[j]
    return out


def h1(asset):
    D = Q.D_of("gold_lh" if asset == "gold" else "btc")
    thr = -0.10 if asset == "btc" else -0.05
    mn = Q.fwd_path_min(D, 10)
    y = np.where(np.isfinite(mn), (mn <= thr).astype(float), np.nan)
    avail = Q.known_at(D, 10)
    r21 = trailing_ret(D, 21)
    crowd = btc_crowding(D) if asset == "btc" else gold_crowding(D)
    cnames = list(crowd)
    refits = Q.month_starts(D.days)
    days = D.days
    if asset == "btc":
        frozen_cut = next(i for i, d in enumerate(days) if d >= dt.date(2022, 9, 1))
    else:
        frozen_cut = next(i for i, d in enumerate(days) if d > Q.FROZEN_CUT)
    out, P = {}, {}
    for frozen in (False, True):
        lv = np.log(vol_forecast(D, frozen=frozen))
        Xb = np.c_[lv, r21]
        Xc = np.c_[Xb, np.column_stack([crowd[c] for c in cnames])]
        ready = D.decide & np.isfinite(Xc).all(1)  # same training rows for both models
        sfx = "_frozen" if frozen else ""
        for name, X in (("H1_base", Xb), ("H1_crowd", Xc)):
            P[name + sfx] = Q.walk_logit(X, y, ready, refits, avail, frozen_cut=frozen_cut if frozen else None)
    # evaluation
    e0 = Q.EVAL0
    res = {}
    for sfx in ("", "_frozen"):
        pb, pc = P["H1_base" + sfx], P["H1_crowd" + sfx]
        ok = D.decide & np.isfinite(pb) & np.isfinite(pc) & np.isfinite(y) & np.array([d >= e0 for d in days])
        dl = Q.logloss(pb[ok], y[ok]) - Q.logloss(pc[ok], y[ok])
        brier_b = float(np.mean((pb[ok] - y[ok]) ** 2))
        brier_c = float(np.mean((pc[ok] - y[ok]) ** 2))
        clim = float(np.mean((y[ok] - np.mean(y[ok])) ** 2))
        # reliability (deciles of crowd p)
        q = np.quantile(pc[ok], np.linspace(0, 1, 6))
        rel = []
        for a, b in zip(q[:-1], q[1:]):
            s = (pc[ok] >= a) & (pc[ok] <= b)
            rel.append([round(float(pc[ok][s].mean()), 3), round(float(y[ok][s].mean()), 3), int(s.sum())])
        res["learning" if not sfx else "frozen"] = dict(
            eval_start=str(np.array(days)[ok][0]), eval_end=str(np.array(days)[ok][-1]), n=int(ok.sum()),
            crash_rate=round(float(y[ok].mean()), 4), logloss_gain=Q.boot(dl), brier_base=round(brier_b, 5),
            brier_crowd=round(brier_c, 5), brier_climatology_insample=round(clim, 5),
            bss_crowd_vs_base=round(1 - brier_c / brier_b, 4), reliability_crowd=rel)
    # sizing overlay on the quant-only base (report only)
    res["overlay"] = crash_overlay(asset, P["H1_crowd"], days)
    RES[f"H1_{asset}"] = res
    cols = {m: {"p_crash_10d": P[m]} for m in P}
    for m in cols:
        cols[m]["y_realised_crash_10d_NOT_A_FEATURE"] = y
    feats = {"H1_features": {c: crowd[c] for c in cnames}}
    Q.write_csv(os.path.join(Q.OUT, f"h1_crash_{asset}.csv"), days, {**cols, **feats}, rows_mask=D.decide)
    return res


def crash_overlay(asset, p, days_p):
    D = sim.Data(asset, start="2014-09-18" if asset == "btc" else "2014-01-01")
    pm = dict(zip(days_p, p))
    pc = np.array([pm.get(d, np.nan) for d in D.days])
    vol = vol_forecast(D)
    size = np.nan_to_num(np.clip(u3.TARGET[asset] / np.where(vol > 0, vol, np.nan), 0, 1))
    base = u3.base_signal(D) * size
    pbar = np.full(len(pc), np.nan)
    acc = []
    for i in range(len(pc)):  # mean predicted crash rate so far (training-period proxy), known at i
        if np.isfinite(pc[i]):
            acc.append(pc[i])
        if acc:
            pbar[i] = np.mean(acc)
    mult = np.where(np.isfinite(pc), np.clip((1 - pc) / (1 - pbar), 0, 1), 1.0)
    rb = sim.run(D, base, "base", band=0.1)
    ro = sim.run(D, base * mult, "base x crash_mult", band=0.1)
    mb, mo = sim.metrics(D, rb), sim.metrics(D, ro)
    i0, i1 = u3.phase2.window(D)
    diff = (ro["net"] - rb["net"])[i0:i1]
    b = Q.boot(diff)
    return dict(base=mb, overlay=mo, excess_ann_pct=round(b["mean"] * 365 * 100, 2),
                ci90_ann_pct=[round(x * 365 * 100, 2) for x in b["ci90"]], p_one_sided=b["p_one_sided"])


# ---------------------------------------------------------------- H3
RELEASES = None


def releases():
    global RELEASES
    if RELEASES is None:
        out = []
        for name, typ in (("e_cpi_release", "CPI"), ("e_nfp_release", "NFP"), ("e_fomc_release", "FOMC")):
            for r in pit.series(name):
                t = ts(r["t"])
                if t.date() <= Q.HOLD:
                    out.append((t, typ))
        RELEASES = sorted(out)
    return RELEASES


def close_time(asset, d):
    if asset == "btc":
        return dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc) + dt.timedelta(days=1)
    return dt.datetime(d.year, d.month, d.day, 13, 30, tzinfo=NY).astimezone(dt.timezone.utc)


def event_flags(D):
    """types[i] = set of release types inside the executed window of a decision at panel day i (known in advance)."""
    asset = "btc" if D.asset == "btc" else "gold"
    idx = Q.dec_index(D)
    pos = {k: m for m, k in enumerate(idx)}
    rel = releases()
    tt = [t for t, _ in rel]
    types = [set() for _ in D.days]
    for i in idx:
        e = D.exec_idx[i]
        if e < 0 or pos[e] + 1 >= len(idx):
            continue
        a = close_time(asset, dt.date.fromisoformat(D.close_date[e]))
        b = close_time(asset, dt.date.fromisoformat(D.close_date[idx[pos[e] + 1]]))
        j = np.searchsorted(tt, a, side="right")
        while j < len(rel) and rel[j][0] <= b:
            types[i].add(rel[j][1])
            j += 1
    return types


def h3(asset):
    D = Q.D_of("gold_lh" if asset == "gold" else "btc")
    types = event_flags(D)
    ev = np.array([bool(s) for s in types])
    r = D.ret_exec
    ok = D.decide & np.isfinite(r) & np.array([d <= Q.HOLD for d in D.days])
    rng = np.random.default_rng(Q.SEED)
    days = np.array(D.days)

    def stat(mask, flag):
        return float(r[mask & flag].mean() - r[mask & ~flag].mean())

    def perm_p(mask, flag, nperm=5000):
        obs = stat(mask, flag)
        x, f = r[mask], flag[mask]
        k = int(f.sum())
        cnt = 0
        for _ in range(nperm):
            s = np.zeros(len(x), bool)
            s[rng.choice(len(x), k, replace=False)] = True
            cnt += (x[s].mean() - x[~s].mean()) >= obs
        return obs, (cnt + 1) / (nperm + 1)

    res = {}
    dev = ok & (days >= Q.EVAL0)
    pre = ok & (days < Q.EVAL0)
    full_obs, full_p = perm_p(ok, ev)
    res["primary"] = dict(sample=f"{days[ok][0]}..{days[ok][-1]}", n_event=int((ok & ev).sum()), n_other=int((ok & ~ev).sum()),
                          mean_event_bp=round(1e4 * float(r[ok & ev].mean()), 2), mean_other_bp=round(1e4 * float(r[ok & ~ev].mean()), 2),
                          diff_bp=round(1e4 * full_obs, 2), p_perm=full_p)
    d_obs, d_p = perm_p(dev, ev)
    res["dev_2020_2025"] = dict(n_event=int((dev & ev).sum()), diff_bp=round(1e4 * d_obs, 2), p_perm=d_p)
    p_obs, p_p = perm_p(pre, ev)
    res["pre_2020"] = dict(n_event=int((pre & ev).sum()), diff_bp=round(1e4 * p_obs, 2), p_perm=p_p)
    for typ in ("CPI", "NFP", "FOMC"):
        f = np.array([typ in s for s in types])
        o, p = perm_p(ok, f, 2000)
        res[f"type_{typ}"] = dict(n=int((ok & f).sum()), diff_bp=round(1e4 * o, 2), p_perm=p)
    # placebo: decision day before each event window
    idx = Q.dec_index(D)
    prev = np.zeros(len(ev), bool)
    for m in range(1, len(idx)):
        if ev[idx[m]] and not ev[idx[m - 1]]:
            prev[idx[m - 1]] = True
    o, p = perm_p(ok & ~ev, prev)
    res["placebo_pre_event_day"] = dict(n=int((ok & prev).sum()), diff_bp=round(1e4 * o, 2), p_perm=p)
    # walk-forward component: expanding premium known at each day (outcomes known by then), shrunk by max(0, 1-1/t^2)
    avail = Q.known_at(D, 1)
    n = len(D.days)
    out = {m: {"event_day": ev.astype(float), "event_premium": np.full(n, np.nan), "p_up_1": np.full(n, np.nan)}
           for m in ("H3_premium", "H3_premium_frozen")}
    vol = sim.ewvol(D.ret_known, 20, D.cfg["ppy"]) / math.sqrt(D.cfg["ppy"])
    order = np.argsort(avail)
    av_sorted = avail[order]
    frozen_i = next(i for i, d in enumerate(D.days) if d > Q.FROZEN_CUT)
    cache = {}

    def est(cut):
        if cut in cache:
            return cache[cut]
        k = np.searchsorted(av_sorted, cut, side="left")
        rows = order[:k]
        rows = rows[ok[rows]]
        e, o_ = r[rows][ev[rows]], r[rows][~ev[rows]]
        if len(e) < 30:
            cache[cut] = None
            return None
        diff = e.mean() - o_.mean()
        se = math.sqrt(e.var(ddof=1) / len(e) + o_.var(ddof=1) / len(o_))
        t = diff / se if se > 0 else 0
        cache[cut] = (o_.mean(), diff * max(0.0, 1 - 1 / t ** 2) if t else 0.0)
        return cache[cut]

    ms = set(Q.month_starts(D.days))
    cur = None
    for i in range(n):
        if i in ms or cur is None:
            cur = est(i)
        for m, e_ in (("H3_premium", cur), ("H3_premium_frozen", est(frozen_i) if i >= frozen_i else None)):
            if e_ is None or not D.decide[i] or not np.isfinite(vol[i]) or vol[i] <= 0:
                continue
            mu, prem = e_
            out[m]["event_premium"][i] = prem
            out[m]["p_up_1"][i] = ND.cdf((mu + prem * ev[i]) / vol[i])
    # score the component's p_up_1 on dev event days: Brier vs the same model without the premium
    for m in out:
        p = out[m]["p_up_1"]
        s = dev & ev & np.isfinite(p)
        yy = (r[s] > 0).astype(float)
        res[f"score_{m}"] = dict(n=int(s.sum()), brier=round(float(np.mean((p[s] - yy) ** 2)), 5),
                                 hit_up_share=round(float(yy.mean()), 4))
    RES[f"H3_{asset}"] = res
    Q.write_csv(os.path.join(Q.OUT, f"h3_event_{asset}.csv"), D.days, out, rows_mask=D.decide)
    return res


# ---------------------------------------------------------------- H6
LABELS = ("bull", "sideways", "bear", "volatile")


def regimes(D):
    idx = Q.dec_index(D)
    rk = D.ret_known
    n = len(D.days)
    lab = np.array([""] * n, dtype=object)
    hist_r, hist_v = [], []
    cur = ""
    for m, i in enumerate(idx):
        if m >= 64:
            ret63 = D.px[i] / D.px[idx[m - 63]] - 1
            v63 = np.nanstd(rk[idx[m - 62:m + 1]])
            if len(hist_r) >= 252:
                hr, hv = np.array(hist_r), np.array(hist_v)
                if v63 >= np.quantile(hv, 2 / 3):
                    cur = "volatile"
                elif ret63 >= np.quantile(hr, 2 / 3):
                    cur = "bull"
                elif ret63 <= np.quantile(hr, 1 / 3):
                    cur = "bear"
                else:
                    cur = "sideways"
            hist_r.append(ret63)
            hist_v.append(v63)
        nxt = idx[m + 1] if m + 1 < len(idx) else n
        lab[i:nxt] = cur
    return lab


def h6(asset):
    D = sim.Data(asset, start="2014-09-18" if asset == "btc" else "2014-01-01")
    lab = regimes(D)
    res = {}
    cols = {}
    i0, i1 = u3.phase2.window(D)
    for frozen in (False, True):
        vol = vol_forecast(D, frozen=frozen)
        size = np.nan_to_num(np.clip(u3.TARGET[asset] / np.where(vol > 0, vol, np.nan), 0, 1))
        base_w = u3.base_signal(D) * size
        rb = sim.run(D, base_w, "base", band=0.1)
        net, held = rb["net"], rb["held"]
        avail = np.arange(len(D.days)) + 2 + D.cfg["lag"]  # net[i] is known about 1+lag days later
        mult_tab = {}

        def fit(cut):
            ok = (avail < cut) & (held > 0) & rb["valid"]
            x = net[ok]
            if len(x) < 252 or x.std() == 0:
                return {l: 1.0 for l in LABELS}
            sp = x.mean() / x.std() * math.sqrt(365)
            if sp <= 0:
                return {l: 1.0 for l in LABELS}
            m = {}
            for l in LABELS:
                xr = net[ok & (lab == l)]
                nr = len(xr)
                sr = xr.mean() / xr.std() * math.sqrt(365) if nr > 20 and xr.std() > 0 else sp
                srs = (nr * sr + 252 * sp) / (nr + 252)
                m[l] = float(np.clip(srs / sp, 0, 1.5))
            return m

        mult = np.ones(len(D.days))
        if frozen:
            cut = next(i for i, d in enumerate(D.days) if d > Q.FROZEN_CUT)
            mt = fit(cut)
            mult_tab["fixed"] = mt
            for i in range(len(D.days)):
                mult[i] = mt.get(lab[i], 1.0)
        else:
            qs = Q.quarter_starts(D.days)
            bounds = [0] + qs + [len(D.days)]
            for a, b in zip(bounds[:-1], bounds[1:]):
                mt = fit(a)
                if D.days[a] >= dt.date(2019, 12, 1):
                    mult_tab[str(D.days[a])] = {k: round(v, 3) for k, v in mt.items()}
                for i in range(a, b):
                    mult[i] = mt.get(lab[i], 1.0)
        w = np.clip(base_w * mult, 0, 1)
        rr = sim.run(D, w, "H6 regime-sized", band=0.1)
        diff = (rr["net"] - rb["net"])[i0:i1]
        b = Q.boot(diff)
        mb, mr = sim.metrics(D, rb), sim.metrics(D, rr)
        # x2 costs
        cfg = dict(D.cfg)
        D.cfg = dict(cfg, fee=2 * cfg["fee"], slip=2 * cfg["slip"], vol_slip=2 * cfg["vol_slip"])
        rb2, rr2 = sim.run(D, base_w, "base x2", band=0.1), sim.run(D, w, "H6 x2", band=0.1)
        D.cfg = cfg
        d2 = (rr2["net"] - rb2["net"])[i0:i1]
        b2 = Q.boot(d2)
        byreg = {}
        for l in LABELS:
            s = (lab[i0:i1] == l)
            byreg[l] = dict(days=int(s.sum()), base_ann_pct=round(rb["net"][i0:i1][s].mean() * 365 * 100, 1),
                            h6_ann_pct=round(rr["net"][i0:i1][s].mean() * 365 * 100, 1))
        key = "frozen" if frozen else "learning"
        res[key] = dict(base=mb, h6=mr, excess_ann_pct=round(b["mean"] * 365 * 100, 2),
                        ci90_ann_pct=[round(x * 365 * 100, 2) for x in b["ci90"]], p_one_sided=b["p_one_sided"],
                        sharpe_higher=bool(mr["sharpe"] > mb["sharpe"]),
                        x2_costs=dict(excess_ann_pct=round(b2["mean"] * 365 * 100, 2), p_one_sided=b2["p_one_sided"]),
                        by_regime=byreg, multipliers=mult_tab)
        sfx = "_frozen" if frozen else ""
        cols["H6_regime" + sfx] = {"regime": lab, "size_mult": mult, "exposure": w}
        cols["H6_base" + sfx] = {"regime": lab, "size_mult": np.ones(len(D.days)), "exposure": base_w}
    RES[f"H6_{asset}"] = res
    Q.write_csv(os.path.join(Q.OUT, f"h6_regime_{asset}.csv"), D.days, cols, rows_mask=D.decide)
    return res


def main(which):
    path = os.path.join(Q.OUT, "daily_results.json")
    if os.path.exists(path):
        RES.update(json.load(open(path)))
    for h in which:
        for a in ("btc", "gold"):
            print(h, a, flush=True)
            {"h1": h1, "h3": h3, "h6": h6}[h](a)
            os.makedirs(Q.OUT, exist_ok=True)
            json.dump(RES, open(path, "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1:] or ["h1", "h3", "h6"])
