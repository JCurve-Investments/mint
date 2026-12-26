"""Blind hourly ledger of version 2 (ROUND4, team v2). Written from SPEC_V2.md only; no line of refine/safe*/code was read before it was committed.
Hour index t = the moment t hours after 21 July 2015 00:00 UTC; P[t] = last trade at that moment; Hi/Lo[t] = extremes in the hour that ends at t."""
import os, sys, numpy as np, pandas as pd
from numba import njit
RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); END = pd.Timestamp("2025-07-01"); T0 = pd.Timestamp("2015-07-21")
# ---- state vector: every dollar or coin has one place
CE, D, Q, CK, G, B, WAY, DUE, KIND, ALIVE, PF, FIX, BK, LOW, CR, SPR, NS = 0, 2, 4, 6, 8, 10, 11, 12, 13, 14, 16, 17, 18, 34, 38, 44, 46
# books: BK+4*j = held, index, peak, v ; SPR: last w, last gold size
# ---- parameters
PN = ["S", "Sband", "C", "Clo", "Chi", "Dt", "Dlo", "Dhi", "delay", "chk", "haircut", "mm", "fc", "s0", "s1", "cx", "cf", "both", "borrow", "ffee", "gc", "gfee", "liqfee", "act", "fundhours", "trig", "bdt", "gdt", "autoconv", "autofee", "stop", "stopslip", "sellfund", "vstorm", "Sstorm", "rcap", "stoplink", "k", "ma", "crash"]
BASE = dict(S=.375, Sband=.0375, C=.24, Clo=.168, Chi=.312, Dt=0., Dlo=-.05, Dhi=.05, delay=24, chk=0, haircut=.95, mm=.01, fc=.0005, s0=.0003, s1=.02, cx=.001, cf=.0005, both=.0002, borrow=.05, ffee=.0025, gc=.0005, gfee=.001, liqfee=.01, act=1, fundhours=0, trig=0, bdt=.02, gdt=.02, autoconv=0, autofee=.005, stop=0, stopslip=.01, sellfund=0, vstorm=9., Sstorm=.375, rcap=99., stoplink=0, k=1., ma=0, crash=0.)
def par(**k): assert set(k) <= set(PN), k; return np.array([float({**BASE, **k}[n]) for n in PN])
AC = ["coin", "contract", "gold", "tbill", "borrow", "funding", "fees_fund", "cost_btc", "cost_correct", "cost_refill", "cost_gold", "liq", "lost", "crash"]
OUT = ["E", "cx1", "cx2", "d1", "d2", "k1", "k2", "g1", "g2", "bills", "way", "Qnet", "cover_up", "closed", "X", "S", "moves", "err", "cover_dn", "w", "crashpot"]

@njit(cache=True)
def eq_at(st, k, pm, p, hc, mm):
    """Exchange k's cover at mark pm, last settlement at p: dollars + haircut coins - demand."""
    return st[D + k] + st[Q + k] * (pm - p) + hc * st[CE + k] * pm - mm * abs(st[Q + k]) * pm
@njit(cache=True)
def jump(st, k, p, hc, mm, up):
    """Instant price change that just closes exchange k (inf = none)."""
    q, c = st[Q + k], st[CE + k]; a = st[D + k] + (hc * c - mm * abs(q)) * p
    if a <= 0: return 0.
    s = (q + hc * c - mm * abs(q)) * p
    if up: return -a / s if s < 0 else np.inf
    x = -a / s if s > 0 else -np.inf
    return x if x > -1 else -np.inf

@njit(cache=True)
def sim(P, Hi, Lo, F, I, ny, gp, gdec, wg, KC, t0, t1, st, x, m, mk, hcs, blk, noex, acc, out, rec):
    """Steps from moment t0 (state st already valid there, that moment's orders done) to t1. m: factor on price per hour since t0 (stress path), mk: mark over price, hcs: haircut (nan = base),
    blk: 1 = no transfers, noex: 1 = no orders at exchanges, 2 = broker shut (no gold, fund or T-bill trade, no wire), 3 = both, 4 = gold funds shut. Returns first closing hour or -1."""
    S, Sb, C, Clo, Chi, Dt, Dlo, Dhi, delay, chk, hc0, mm, fc, s0, s1, cx, cf, both, bor, ffee, gc, gfee, lq, act, fundh, trig, bdt, gdt, autoc, afee, stop, sslip, sellf, vst, Sst, rcap, slink, kk, ma, crash = x
    first = -1; E0 = 0.; n = len(m); done = 0
    def_ = 0
    p = P[t0] * m[0]
    for k in range(2): E0 += (st[CE + k] + st[CK + k]) * p + st[D + k] + st[G + k] * gp[t0 // 24]
    E0 += st[B] + st[WAY] + st[CR]; a0 = acc.sum()
    for t in range(t0 + 1, t1 + 1):
        i = t - t0; f = m[i] if i < n else m[n - 1]; fp = m[i - 1] if i - 1 < n else m[n - 1]; pp = P[t - 1] * fp; p = P[t] * f; mark = mk[i] if i < n else 1.; hc = hcs[i] if i < n and hcs[i] == hcs[i] else hc0
        b_ = blk[i] if i < n else 0.; nxr = noex[i] if i < n else 0.; nx = 1. if nxr == 1 or nxr == 3 else 0.; bc = nxr == 2 or nxr == 3; gx = nxr >= 2; day = t // 24; h = t % 24; closed = 0.
        fm = f if f > fp else fp; fl = f if f < fp else fp
        hi = max(Hi[t] * f, p, pp); lo = min(Lo[t] * f, p, pp)
        # 1. forced closing inside the hour, at the high and at the low, before settlement
        for k in range(2):
            if st[Q + k] != 0:
                for z in (hi, lo):
                    pm = z * (mark if z >= pp else 2 - mark)
                    if st[Q + k] != 0 and stop > 0 and z == hi and st[Q + k] < 0 and z >= pp:   # standing orders: buy back the short and sell the same coins when cover per dollar short falls under `stop`
                        qa = -st[Q + k]; den = qa * (1 + mm + stop) - hc * st[CE + k]; pt = (st[D + k] + qa * pp) / den if den > 0 else 1e18   # mark at which the orders go off if trading is continuous
                        if pt < pm and st[CE + k] > 0 and (slink == 0 or eq_at(st, k, pm, pp, hc, mm) >= 0):                          # slink = 1: a gap jumps over the orders
                            zt = max(pt * z / pm, pp) if slink == 0 else z
                            r = min(qa, st[CE + k]); gap = sslip * r * zt; c = r * zt * (cx + fc); st[D + k] += -r * (zt - pp) + r * zt - gap - c; acc[8] -= gap + c; acc[1] -= r * (zt - pp); acc[0] += r * (zt - pp); st[CE + k] -= r; st[Q + k] += r
                    if st[Q + k] != 0 and eq_at(st, k, pm, pp, hc, mm) < 0:
                        g = st[Q + k] * (pm - pp); c = lq * abs(st[Q + k]) * pm; st[D + k] += g - c; acc[1] += g; acc[11] -= c; st[Q + k] = 0; closed += 1
                        if first < 0: first = i
                        if st[FIX] == 0: st[FIX] = t + act
        # 2. settle the hour
        for k in range(2):
            g = st[Q + k] * (p - pp); st[D + k] += g; acc[1] += g; acc[0] += (st[CE + k] + st[CK + k]) * (p - pp)
            u = -st[Q + k] * p * F[t]; st[D + k] += u; acc[5] += u
            if st[D + k] < 0: u = st[D + k] * (I[day] * 365 + .0025 + bor) / 8760; st[D + k] += u; acc[4] += u
            u = st[CK + k] * ffee / 8760; st[CK + k] -= u; acc[6] -= u * p
            u = st[G + k] * gfee / 8760; st[G + k] -= u; acc[6] -= u * gp[(t - 1) // 24]
            if autoc > 0 and st[D + k] < 0 and st[CE + k] > 0: r = min(st[CE + k] * p, -st[D + k] / (1 - afee)); st[CE + k] -= r / p; st[D + k] += r * (1 - afee); acc[8] -= r * afee
        u = st[B] * I[(t - 1) // 24] / 24; st[B] += u; acc[3] += u
        if h == 0:
            for k in range(2): acc[2] += st[G + k] * (gp[day] - gp[day - 1])
        nal = st[ALIVE] + st[ALIVE + 1]
        coins = (st[CE] + st[CE + 1] + st[CK] + st[CK + 1]) * p; E = coins + st[D] + st[D + 1] + st[B] + st[WAY] + st[CR] + (st[G] + st[G + 1]) * gp[day]
        if E <= 1e-3 * E0:                                      # the account is gone (only in invented paths)
            if rec: out[i:] = 0.; out[i:, 13] = 1.
            return first if first > 0 else i
        # 3. money that arrives, sized now. KIND 1 dollars, 2 coins, 3 both
        if st[DUE] > 0 and t >= st[DUE] and b_ == 0 and nx == 0 and not bc and nal > 0 and (fundh == 0 or ny[t] == 1):
            exc = (st[CE] * st[ALIVE] + st[CE + 1] * st[ALIVE + 1]) * p; exd = st[D] * st[ALIVE] + st[D + 1] * st[ALIVE + 1]; way = st[WAY]; did = 0
            if exd > Dhi * E or exd < Dlo * E:
                for k in range(2):
                    if st[ALIVE + k] > 0:
                        u = Dt * E / nal - st[D + k]
                        if u < 0: st[D + k] += u; st[B] -= u
                        else: u = min(u, way + max(st[B], 0)); a = min(u, way); way -= a; st[B] -= u - a; st[D + k] += u
                did = 1
            if exc < Clo * E:
                u = C * E - exc; u = min(u, (st[CK] + st[CK + 1]) * p, way + max(st[B], 0)); c = u * (cx + cf + both); fr = u / max((st[CK] + st[CK + 1]) * p, 1e-12)
                for k in range(2):
                    st[CK + k] -= st[CK + k] * fr
                    if st[ALIVE + k] > 0: st[CE + k] += u / p / nal
                a = min(u, way); way -= a; st[B] += a - c   # wire buys coins, fund sale of the same worth lands at the broker; anything over the wire is netted at the broker
                acc[9] -= c; did = 1
            elif exc > Chi * E:
                u = exc - C * E; c = u * (cx + cf + both); fr = u / exc
                for k in range(2):
                    if st[ALIVE + k] > 0: st[CE + k] -= st[CE + k] * fr
                    st[CK + k] += u / p / 2
                st[B] -= c; acc[9] -= c; did = 1
            st[B] += way; st[WAY] = 0; st[DUE] = 0; done += did
        qa0, qa1 = st[Q], st[Q + 1]
        # 4. coins bought in funds at the next session (contract moves in the same moment)
        if st[PF] > 0 and ny[t] == 1 and nx == 0 and not bc and nal > 0:
            u = min(st[PF], max(st[B], 0)); c = u * (cf + fc + both); st[B] -= u + u * cf + u * both; acc[8] -= c; st[PF] = 0
            for k in range(2):
                st[CK + k] += u / p / 2
                if st[ALIVE + k] > 0: st[Q + k] -= u / p / nal; st[D + k] -= u * fc / nal
        # 5. gold of the finished session
        if h == 0 and gdec[day] and not gx:
            E = (st[CE] + st[CE + 1] + st[CK] + st[CK + 1]) * p + st[D] + st[D + 1] + st[B] + st[WAY] + st[CR] + (st[G] + st[G + 1]) * gp[day]
            have = (st[G] + st[G + 1]) * gp[day]; want = .5 * kk * wg[day] * E
            if wg[day] != st[SPR + 1] or abs(have - want) > gdt * E:
                u = want - have; c = abs(u) * gc
                for k in range(2): st[G + k] += u / gp[day] / 2
                st[B] -= u + c; acc[10] -= c
            st[SPR + 1] = wg[day]
        # 6. correction of coins at 00:00
        if h == 0 and nx == 0 and nal > 0:
            ct = st[CE] + st[CE + 1] + st[CK] + st[CK + 1]; Sn = Sst if np.sqrt(max(st[BK + 3], 0)) > vst else S; u = Sn * E - ct * p
            if u > 0 and rcap < 99 and nal < 2:                    # only after one exchange has failed
                room = rcap * (st[CE] * st[ALIVE] + st[CE + 1] * st[ALIVE + 1]) * p + (st[Q] + st[Q + 1]) * p; u = min(u, max(room, 0.))
            if abs(u) > Sb * E and st[PF] == 0:
                goal = ct * p + u
                if u < 0 and sellf > 0 and not bc and (fundh == 0 or (t + 15 < len(ny) and ny[t + 15] == 1)):   # too many coins: exchanges keep up to C, the rest leaves the coin funds, money to the broker
                    exc = (st[CE] * st[ALIVE] + st[CE + 1] * st[ALIVE + 1]) * p; fromf = min(-u - min(-u, max(exc - C * E, 0.)), (st[CK] + st[CK + 1]) * p)
                    if fromf > 0:
                        fr = fromf / ((st[CK] + st[CK + 1]) * p); c = fromf * (cf + fc + both); acc[8] -= c; st[B] += fromf * (1 - cf - both)
                        for k in range(2):
                            st[CK + k] -= st[CK + k] * fr
                            if st[ALIVE + k] > 0: st[Q + k] += fromf / p / nal; st[D + k] -= fromf * fc / nal
                        u += fromf
                if u < 0:
                    exc = (st[CE] * st[ALIVE] + st[CE + 1] * st[ALIVE + 1]) * p; u = min(max(u, -exc), -1e-12); c = -u * (cx + fc + both); acc[8] -= c
                    for k in range(2):
                        if st[ALIVE + k] > 0: a = u * st[CE + k] * p / exc if exc > 0 else 0.; st[CE + k] += a / p; st[D + k] -= a; st[Q + k] -= u / p / nal; st[D + k] -= c / nal
                else:
                    for k in range(2):
                        if st[ALIVE + k] > 0:
                            a = min(max(st[D + k], 0.) / (1 + cx + fc + both), u / nal); c = a * (cx + fc + both); st[CE + k] += a / p; st[D + k] -= a + c; st[Q + k] -= a / p; acc[8] -= c
                    r = goal - (st[CE] + st[CE + 1] + st[CK] + st[CK + 1]) * p
                    if r > 1e-6 * E and not bc:
                        if fundh > 0: st[PF] = r
                        else:
                            u = min(r, max(st[B], 0)); c = u * (cf + fc + both); acc[8] -= c; st[B] -= u + u * (cf + both)
                            for k in range(2):
                                st[CK + k] += u / p / 2
                                if st[ALIVE + k] > 0: st[Q + k] -= u / p / nal; st[D + k] -= u * fc / nal
        # 6b. crash-order dollars: a separate pot, never margin; filled up from or emptied to T-bills when off by a fifth
        if crash > 0 and h == 0:
            u = KC[day - 1] * E * crash / .1; st[CR] += u; acc[13] += u
            if abs(st[CR] - crash * E) > .2 * crash * E and not bc: u = crash * E - st[CR]; st[CR] += u; st[B] -= u
        # 7. trend: one of the four books, then the contract
        if h % 6 == 0:
            j = h // 6; s = BK + 4 * j; r = p / (P[t - 24] * (m[i - 24] if 0 <= i - 24 < n else (1. if i < 24 else m[n - 1]))) - 1
            v = st[s + 3]; v = r * r if v < 0 else L_ * v + (1 - L_) * r * r; st[s + 3] = v
            st[s + 1] *= 1 + st[s] * r; st[s + 2] = max(st[s + 2], st[s + 1])
            old = P[t - 720] * (m[i - 720] if 0 <= i - 720 < n else (1. if i < 720 else m[n - 1])) if t >= 720 else 1e18
            w = min(.4 / np.sqrt(v * 365), 1.) if p > old else 0.
            low = 0.
            if ma > 0 and t >= 24 * 199 + 24:
                a = 0.
                for z in range(200): a += P[t - 24 * z] * (m[i - 24 * z] if 0 <= i - 24 * z < n else (1. if i < 24 * z else m[n - 1]))
                low = 1. if p < a / 200 else 0.
            if low > 0: w *= .5
            if st[s + 1] < .85 * st[s + 2]: w *= .5
            w = min(w, .85)
            if abs(w - st[s]) > .2 or (w == 0 and st[s] > 0) or (ma > 0 and low != st[LOW + j] and w != st[s]): st[s] = w
            st[LOW + j] = low
            sg = np.sqrt(v)
        W = (st[BK] + st[BK + 4] + st[BK + 8] + st[BK + 12]) / 4
        fix = st[FIX] > 0 and t >= st[FIX]
        if (h % 6 == 0 or fix) and nx == 0 and nal > 0:
            E = (st[CE] + st[CE + 1] + st[CK] + st[CK + 1]) * p + st[D] + st[D + 1] + st[B] + st[WAY] + st[CR] + (st[G] + st[G + 1]) * gp[day]; X = .5 * kk * W * E
            net = (st[CE] + st[CE + 1] + st[CK] + st[CK + 1] + st[Q] + st[Q + 1]) * p; u = X - net; ch = abs(W - st[SPR]) > 1e-12
            if ch or fix or (h == 0 and abs(u) > bdt * E):
                sg = np.sqrt(st[BK + 4 * (h // 6) + 3]); c = abs(u) * (fc + s0 + s1 * sg); acc[7] -= c
                tot = st[Q] + st[Q + 1] + u / p
                for k in range(2):
                    if st[ALIVE + k] > 0: st[Q + k] = tot / nal; st[D + k] -= c / nal
                st[SPR] = W; st[FIX] = 0
        # 7b. an exchange opens more contract only against 5% of its worth in dollars and valued coins (stress only; never binds in the past)
        for k in range(2):
            q0 = abs(qa0 if k == 0 else qa1); lim = max(st[D + k] + hc * st[CE + k] * p, 0.) / (.05 * p); qn = abs(st[Q + k])
            if qn > q0 + 1e-15 and qn > lim: st[Q + k] = np.sign(st[Q + k]) * max(lim, q0)
        # 8. the daily check (trig = 1: also at every hour)
        if (h == int(chk) or trig > 0) and st[DUE] == 0 and nal > 0 and not bc:
            exc = (st[CE] * st[ALIVE] + st[CE + 1] * st[ALIVE + 1]) * p; exd = st[D] * st[ALIVE] + st[D + 1] * st[ALIVE + 1]; k1 = exc < Clo * E or exc > Chi * E; k2 = exd > Dhi * E or exd < Dlo * E
            if k1 or k2:
                st[DUE] = t + max(delay, 1); u = 0.
                if exc < Clo * E: u += (C * E - exc) * 1.0
                if exd < Dlo * E: u += Dt * E - exd
                u = min(u, max(st[B], 0)); st[B] -= u; st[WAY] = u
        if rec:
            coins = (st[CE] + st[CE + 1] + st[CK] + st[CK + 1]) * p; E = coins + st[D] + st[D + 1] + st[B] + st[WAY] + st[CR] + (st[G] + st[G + 1]) * gp[day]; o = out[i]
            o[0] = E; o[1] = st[CE] * p; o[2] = st[CE + 1] * p; o[3] = st[D]; o[4] = st[D + 1]; o[5] = st[CK] * p; o[6] = st[CK + 1] * p; o[7] = st[G] * gp[day]; o[8] = st[G + 1] * gp[day]; o[9] = st[B]; o[10] = st[WAY]; o[11] = (st[Q] + st[Q + 1]) * p
            o[12] = min(jump(st, 0, p, hc, mm, True), jump(st, 1, p, hc, mm, True)); o[13] = closed; o[14] = .5 * kk * W * E; o[15] = coins; o[16] = done; o[17] = E - E0 - (acc.sum() - a0); o[18] = max(jump(st, 0, p, hc, mm, False), jump(st, 1, p, hc, mm, False)); o[19] = W; o[20] = st[CR]
    return first
L_ = .5 ** (1 / 20)

def load(gold="future", fund=.03):
    p = pd.read_parquet(f"{RAW}/trend/btc1h.parquet").c; ix = pd.date_range(T0, END, freq="h"); q = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px
    p = p.reindex(ix); p.iloc[-1] = q.iloc[-1]; P = p.ffill().values; assert ix[-1] == END
    o = pd.read_parquet(f"{RAW}/trend/btc_ohlc.parquet").reindex(ix); Hi = np.fmax(o.h.values, P); Lo = np.fmin(o.l.values, P); pv = np.minimum(np.r_[P[0], P[:-1]], P); Lo = np.where(Lo < .6 * pv, pv, Lo)   # one false print (six cents, 15 April 2017)
    d = pd.date_range("2014-06-02", END); g = pd.read_parquet(f"{RAW}/dd/gold_day.parquet")
    if gold == "future": px, dec = g.px.reindex(d).ffill(), g.dec.reindex(d).eq(True)
    else:
        z = pd.read_csv(f"{RAW}/b1/GLD.csv", parse_dates=["date"]).set_index("date").close; z = z[z.index < END]; z.index = z.index + pd.Timedelta(days=1)
        px = z.reindex(d); dec = px.notna(); px = px.ffill()
        if gold == "fund": k = np.arange(len(d)); px = px * (1.004) ** (k / 365)      # the .4% fee inside GLD's price is taken out; the fund rule charges .10% itself
    sd = pd.Series(_ew(px[dec].pct_change().values), px[dec].index).reindex(d).ffill(); sig = (px.rolling(50).mean() > px.rolling(200).mean()).astype(float)
    i0 = d.get_loc(T0); ii = np.flatnonzero(dec.values); ii = ii[ii >= i0]
    w = _gbook(px.values[ii], np.nan_to_num((sig * np.minimum(.12 / (sd * 252 ** .5), 1)).values[ii])); wg = pd.Series(np.nan, d); wg.iloc[ii] = np.r_[0., w[:-1]]; wg = wg.ffill().fillna(0)
    days = pd.date_range(T0, END); I = np.maximum(g.ir.reindex(days).ffill().values, 0)
    if isinstance(fund, str):
        f = pd.read_parquet(f"{RAW}/mind/funding.parquet"); f = f[f.s == "BTCUSDT"]; f = pd.Series(f.f.astype(float).values, pd.to_datetime(f.t, unit="s").dt.round("h").values); f = f.groupby(level=0).sum(); F = f.reindex(ix); F = np.where(ix < f.index[0], .03 / 8760, F.fillna(0).values)
    else: F = np.full(len(ix), fund / 8760)
    ses = dec.reindex(days + pd.Timedelta(days=1)).eq(True).values; ny = np.repeat(ses, 24)[:len(ix)] & (np.arange(len(ix)) % 24 == 15)
    kc = pd.read_csv("/home/user/mint/research/grand3/portfolio/out/daily.csv", index_col=0, parse_dates=True)["crash orders cautious"]; assert kc.index.max() < END; KC = kc.reindex(days).fillna(0).values   # points of the account earned by 10% of it in crash orders (their cautious level); 0 before 2020
    return dict(KC=KC, P=P, Hi=Hi, Lo=Lo, F=F, I=I, ny=ny.astype(float), gp=px.reindex(days).values, gdec=dec.reindex(days).values, wg=wg.reindex(days).values, ix=ix)
@njit(cache=True)
def _ew(r):
    v = np.full(len(r), np.nan); x = np.nan
    for i in range(len(r)):
        if r[i] == r[i]: x = r[i] ** 2 if x != x else L_ * x + (1 - L_) * r[i] ** 2
        v[i] = x
    return np.sqrt(v)
@njit(cache=True)
def _gbook(p, want):
    n = len(p); w = np.zeros(n); e = k = 1.; h = 0.
    for i in range(n):
        if i: e *= 1 + h * (p[i] / p[i - 1] - 1); k = max(k, e)
        t = min(want[i] * (.5 if e < .85 * k else 1.), .85)
        if abs(t - h) > .2 or (t == 0 and h > 0): h = t
        w[i] = h
    return w
def start(M, x):
    """24 hours in (every book needs one earlier price of its own): $1, coins and contract set, no signal yet."""
    st = np.zeros(NS); p = M["P"][24]; S, C, cr = x[0], x[2], x[-1]; st[CE:CE + 2] = C / 2 / p; st[CK:CK + 2] = (S - C) / 2 / p; st[Q:Q + 2] = -S / 2 / p; st[B] = 1 - S - cr; st[CR] = cr; st[ALIVE:ALIVE + 2] = 1; st[BK + 1:BK + 16:4] = 1; st[BK + 2:BK + 16:4] = 1; st[BK + 3:BK + 16:4] = -1
    return st
one, nan, zero = np.ones(1), np.full(1, np.nan), np.zeros(1)
def run(M, x=None, t0=24, t1=None, st=None, m=one, mk=one, hc=nan, blk=zero, noex=zero, rec=True):
    x = par() if x is None else x; t1 = len(M["P"]) - 1 if t1 is None else t1; st = start(M, x) if st is None else st.copy(); acc = np.zeros(len(AC)); out = np.full((t1 - t0 + 1, len(OUT)) if rec else (1, len(OUT)), np.nan)
    L = max(map(len, (m, mk, hc, blk, noex))); ext = lambda a, v: np.r_[a, np.full(L - len(a), v)].astype(float); m, mk, hc, blk, noex = ext(m, m[-1]), ext(mk, 1.), ext(hc, np.nan), ext(blk, 0.), ext(noex, 0.)   # one length, so numba never reads past an end
    f = sim(M["P"], M["Hi"], M["Lo"], M["F"], M["I"], M["ny"], M["gp"], M["gdec"], M["wg"], M["KC"], t0, t1, st, x, m, mk, hc, blk, noex, acc, out, rec); return st, acc, out, f
def frame(M, out, t0=24): return pd.DataFrame(out, M["ix"][t0:t0 + len(out)], OUT)
W20, W15 = ("2020-01-01", "2025-06-26"), ("2015-10-01", "2025-06-26")
def gf(E, w):
    """growth and worst fall on daily closes; day d's close is the value at 00:00 of d+1."""
    e = E[E.index.hour == 0]; e = e[pd.Timestamp(w[0]):pd.Timestamp(w[1]) + pd.Timedelta(days=1)]; n = (e.index[-1] - e.index[0]).days; return 100 * ((e.iloc[-1] / e.iloc[0]) ** (365 / n) - 1), -100 * (e / e.cummax() - 1).min()

@njit(cache=True)
def batch(P, Hi, Lo, F, I, ny, gp, gdec, wg, KC, T, SS, H, x, m, mk, hcs, blk, noex):
    """The same scenario started from every state in SS (one per moment in T), H hours long. Rows: first closing hour, value at the end / start, lowest value / start, lowest bills / value at start."""
    n = len(T); R = np.zeros((n, 6)); acc = np.zeros(14); out = np.zeros((H + 1, 21))
    for a in range(n):
        st = SS[a].copy(); t0 = int(T[a]); t1 = min(t0 + H, len(P) - 1); p = P[t0]; E = (st[0] + st[1] + st[6] + st[7]) * p + st[2] + st[3] + st[10] + st[11] + st[38] + (st[8] + st[9]) * gp[t0 // 24]
        R[a, 0] = sim(P, Hi, Lo, F, I, ny, gp, gdec, wg, KC, t0, t1, st, x, m, mk, hcs, blk, noex, acc, out, True); R[a, 1] = out[t1 - t0, 0] / E; q = out[1:t1 - t0 + 1]; R[a, 2] = q[:, 0].min() / E; R[a, 3] = q[:, 9].min() / E; R[a, 4] = q[:, 13].sum(); R[a, 5] = E
    return R
KM = ("P", "Hi", "Lo", "F", "I", "ny", "gp", "gdec", "wg", "KC")
def states(M, x, every=24, t0=24):
    """state after the orders of each moment t0 + k*every; stepping equals one long run (checked)."""
    st = start(M, x); acc = np.zeros(14); T = np.arange(t0, len(M["P"]) - 1, every); SS = np.zeros((len(T), NS)); o = np.zeros((every + 1, 21))
    for i, t in enumerate(T):
        SS[i] = st
        if i + 1 < len(T): sim(*[M[k] for k in KM], t, t + every, st, x, one, one, nan, zero, zero, acc, o, False)
    return T, SS
def shock(M, x, T, SS, H, m=one, mk=one, hc=nan, blk=zero, noex=zero):
    L = max(map(len, (m, mk, hc, blk, noex))); ext = lambda a, v: np.r_[a, np.full(L - len(a), v)].astype(float)
    return batch(*[M[k] for k in KM], T.astype(np.int64), SS, H, x, ext(m, m[-1]), ext(mk, 1.), ext(hc, np.nan), ext(blk, 0.), ext(noex, 0.))
