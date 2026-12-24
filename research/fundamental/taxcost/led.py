"""FUNDAMENTAL-1 taxcost ledger: one pooled Bitcoin position, real coins for the funding pair, tax cases plugged in. Paper only; nothing after 30 June 2025."""
import sys, os, glob, zipfile, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/base"); sys.dont_write_bytecode = True
from acct import PX, H1, GPX, G, B, gnew, fund_real, STATS
DT = .25 / 365; LOW = .3541951600275804; SIDE = ("coin", "perp", "etf", "dfut")
IDX = PX.index; MAXD = pd.Timestamp("2025-07-01"); assert IDX.max() <= MAXD
FUND = fund_real.reindex(IDX.normalize()).fillna(.08 / 365).values * 365          # yearly rate, before 2020 the engine's flat 8%
IR = (G.ir.reindex(IDX, method="ffill").values * 365)
GP = GPX.reindex(IDX).ffill().bfill().values
USD = set(pd.read_csv("/tmp/e8/raw/y_GLD.csv").iloc[:, 0].astype(str).str[:10])   # New York trading days
USOPEN = np.array([t.hour == 18 and str(t)[:10] in USD for t in IDX])
def basis():
    """Quarterly future held until 7 days before expiry: its return minus spot's, by day."""
    F = {}
    for f in sorted(glob.glob("/tmp/e8/raw/fund1_taxcost/q/*.zip")):
        z = zipfile.ZipFile(f); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str); a = a[a[0].str.isdigit()].astype(float); F.setdefault(os.path.basename(f).split("-")[0][7:], []).append(pd.Series(a[4].values, pd.to_datetime(a[0], unit="ms") + pd.Timedelta(days=1)))
    F = {k: pd.concat(v).sort_index() for k, v in F.items()}; s = PX[PX.index.hour == 0]; O = {}; ks = sorted(F); roll = []
    for i, k in enumerate(ks):
        e = pd.Timestamp("20" + k) - pd.Timedelta(days=7); st = pd.Timestamp("20" + ks[i - 1]) - pd.Timedelta(days=7) if i else F[k].index[0]
        x = F[k][:MAXD]; r = np.log(x).diff() - np.log(s.reindex(x.index)).diff(); r = r[(r.index > st) & (r.index <= e)]; O.update(r.dropna().to_dict()); roll.append(st)
    return pd.Series(O).sort_index(), roll
BAS, ROLLS = basis()
WB = pd.DataFrame({h: B[f"new{h}"].dropna().reindex(IDX) for h in (0, 6, 12, 18)}).ffill().fillna(0)
WG = gnew[~gnew.index.duplicated()].reindex(IDX).ffill().fillna(0).values
BASE = dict(btc="perp", gold="fund", pair=True, pf=.0005, ps=.0004, cf=.008, cs=.0005, fs=LOW, etf=.0005, etfy=.0025, df=.0005, ds=.0004, gs=.0005, gy=.004, gmin=0., reset="M", pairband=.10, tbg=1., tbb=0., less=.0025, k=1., mult=1., delay=0, lotp=0., lotc=0., lotg=0., pairbad=0., inc=1., pairmult=1.)

def run(start="2020-01-01", end="2025-06-27", tax=None, taxmonth=4, W=None, G_=None, cap0=10000., detail=False, free=False, **kw):
    c = BASE | kw; a = IDX.searchsorted(pd.Timestamp(start)); b = IDX.searchsorted(pd.Timestamp(end), "right"); ix = IDX[a:b]; n = len(ix); px = PX.values[a:b]; gp = GP[a:b]; ir = IR[a:b]; fr = FUND[a:b] * c["fs"]
    late = H1.reindex(ix + pd.Timedelta(hours=c["delay"])).ffill().values if c["delay"] else px
    w = (WB if W is None else W).values[a:b]; nb = w.shape[1]; sh = .5 / nb * c["k"]; g = (WG if G_ is None else G_)[a:b] * .5 * c["k"]; m = c["mult"]
    INST = c["btc"]; sidecost = dict(perp=(c["pf"], c["ps"]), coin=(c["cf"], c["cs"]), etf=(c["etf"], 0.), dfut=(c["df"], c["ds"]))
    gs = dict(fund=c["gs"], fut=.0003, token=c["cf"] + c["cs"] if c.get("tok") is None else c["tok"])[c["gold"]]; gy = c["gy"] if c["gold"] == "fund" else 0.
    bas = BAS.reindex(ix).fillna(0).values if INST == "dfut" else np.zeros(n); rolls = {ix.searchsorted(r) for r in ROLLS if r > ix[0]} if INST == "dfut" else set()
    cash = cap0; tu = np.zeros(nb); pos = dict(coin=0., perp=0., etf=0., dfut=0.); q = 0.; gu = 0.; lots = {k: [] for k in ("coin", "perp", "etf", "dfut", "gold")}; ev = []
    T = dict(btc=0., gold=0., fee=0., slip=0., tfund=0., pfund=0., pairfee=0., gfee=0., fundfee=0., interest=0., tax=0.); per = dict(fee={}, fund=0., interest=0., gfin=0., dfin=0.)
    E = np.zeros(n); tot = np.zeros(n); paid = []; first = np.r_[True, ix.month[1:] != ix.month[:-1]]; hr0 = ix.hour == 0; dwb = np.r_[np.ones((1, nb), bool), np.abs(np.diff(w, axis=0)) > 1e-9]; dg = np.r_[True, np.abs(np.diff(g)) > 1e-9]; op = USOPEN[a:b]; ng = 0; nbt = 0; maxexp = 0.; turn = 0.; missed = 0
    gval = lambda: gu * gp[t] if c["gold"] != "fut" else 0.
    def fill(k, du, p, t):
        """Take units du at price p; realised profits go to ev."""
        L = lots[k]; x = du
        while abs(x) > 1e-15 and L and L[0][0] * x < 0:
            l = L[0]; y = min(abs(x), abs(l[0])) * np.sign(l[0]); ev.append((k, y * (p - l[1]), abs(y) * p, t - l[2])); l[0] -= y; x += y
            if abs(l[0]) < 1e-15: L.pop(0)
        if abs(x) > 1e-15: L.append([x, p, t])
    p0, g0 = px[0], gp[0]; und = pos; pend = False; aim = 0.
    for t in range(n):
        p, z = px[t], gp[t]
        if t:
            dp = p - p0; unit = sum(pos.values()); T["btc"] += (pos["perp"] + q + (unit - pos["perp"] - q)) * dp; T["gold"] += gu * (z - g0); cash += pos["perp"] * dp + pos["dfut"] * dp
            if c["gold"] == "fut": cash += gu * (z - g0); x = -gu * z * ir[t] * DT; cash += x; T["gold"] += x; per["gfin"] += x
            e = cash + (pos["coin"] + pos["etf"]) * p + gval()
            if pos["perp"] or q:
                y = fr[t - 1] * DT * p; x = -pos["perp"] * y; cash += x; per["fund"] += x; T["pfund"] += q * y; T["tfund"] -= (pos["perp"] + q) * y
            if pos["dfut"] and hr0[t]: x = pos["dfut"] * p * bas[t]; cash += x; per["dfin"] += x; T["tfund"] += x
            if pos["etf"]: x = -pos["etf"] * p * c["etfy"] * DT; cash += x; T["fundfee"] += x; per["fee"]["etf"] = per["fee"].get("etf", 0) - x
            if gu and gy: x = -gu * z * gy * DT; cash += x; T["fundfee"] += x; per["fee"]["gold"] = per["fee"].get("gold", 0) - x
            h = .5 * e; gm = gu * z if c["gold"] != "fut" else .1 * gu * z; idle = max(h - gm, 0) * c["tbg"] + max(h - (pos["coin"] + pos["etf"]) * p - .25 * abs(pos["perp"] + pos["dfut"]) * p, 0) * c["tbb"]
            x = idle * max(ir[t] - c["less"], 0) * DT * c["inc"]; cash += x; T["interest"] += x; per["interest"] += x
        e = cash + (pos["coin"] + pos["etf"]) * p + gval(); u = 0.
        if tax is not None and ((hr0[t] and ix[t].month == taxmonth and ix[t].day == 1 and t) or t == n - 1):
            if t == n - 1:
                for k in SIDE: fill(k, -sum(l[0] for l in lots[k]), p, t)
                fill("gold", -sum(l[0] for l in lots["gold"]), z, t)
            x = tax(ev, per, ix[t], t == n - 1); paid.append((ix[t], x, e)); cash -= x; e -= x; T["tax"] += x; ev = []; per = dict(fee={}, fund=0., interest=0., gfin=0., dfin=0.)
            if t == n - 1: E[t] = e; tot[t] = T["tax"]; break
        if t in rolls and pos["dfut"]:
            x = 2 * abs(pos["dfut"]) * p * (c["df"] + c["ds"]) * m; cash -= x; T["fee"] -= x; per["fee"]["dfut"] = per["fee"].get("dfut", 0) + x; y = pos["dfut"]; fill("dfut", -y, p, t); fill("dfut", y, p, t)
        r = c["reset"]; reb = t and ((r == "M" and first[t]) or (r == "Q" and first[t] and ix[t].month % 3 == 1) or (r == "D" and hr0[t]))
        if isinstance(r, float) and hr0[t] and t: reb = abs(tu.sum() * p / e - (w[t] * sh).sum()) > r or abs(gu * z / e - g[t]) > r
        # ---- Bitcoin trend target
        for j in range(nb):
            if dwb[t, j] or reb: tu[j] = w[t, j] * sh * e / p; pend = True
        dq = 0.
        if c["pair"] and (t == 0 or (hr0[t] and abs(q * p / (.375 * e) - 1) > c["pairband"])):
            dq = .375 * e / p - q
            if abs(dq) * p < c["lotc"]: dq = 0.
        dt_ = 0.
        if pend and (INST != "etf" or op[t] or free):
            have = sum(pos.values()) if not c["pair"] or INST != "perp" else pos["perp"] + q
            if c["pair"] and INST == "coin": have = pos["coin"] - q
            dt_ = tu.sum() - have; lot = c["lotp"] if INST in ("perp", "dfut") else c["lotc"]
            if lot and dt_: dt_ = np.sign(dt_) * np.floor(abs(dt_) * p / lot + .5) * lot / p
            pend = False
        f_ = late[t]
        def go(k, du, who):
            nonlocal cash, nbt, turn
            if abs(du) * p < .01: return
            fe, sl = sidecost[k]; nt = abs(du) * f_; x = nt * fe * m; y = nt * (sl + (c["pairbad"] if k == "coin" and who == "pairfee" else 0)) * m
            if k == "etf" and c["gmin"]: x = max(x, c["gmin"])
            if who == "pairfee": x *= c["pairmult"]; y *= c["pairmult"]
            cash -= x + y; per["fee"][k] = per["fee"].get(k, 0) + x + y; nbt += 1; turn += nt / e
            if who == "pairfee": T["pairfee"] -= x + y
            else: T["fee"] -= x; T["slip"] -= y
            cash -= du * f_ if k in ("coin", "etf") else du * (f_ - p); T["btc"] += du * (p - f_); pos[k] += du; fill(k, du, f_, t)
        if dq: go("coin", dq, "pairfee")
        if INST == "perp":
            d_ = dt_ - dq
            if dq and abs(dq) > abs(dt_): go("perp", d_, "pairfee")
            else: go("perp", d_, "trend")
        else:
            if dq: go("perp", -dq, "pairfee")
            go(INST, dt_, "trend")
        q += dq
        # ---- gold
        if dg[t] or reb:
            du = g[t] * e / z - gu; v = abs(du) * z
            if c["lotg"]: v = np.floor(v / c["lotg"] + .5) * c["lotg"]; du = np.sign(du) * v / z
            if v > .01: x = max(v * gs * m, c["gmin"]); cash -= x; T["gfee"] -= x; per["fee"]["gold"] = per["fee"].get("gold", 0) + x; cash -= du * z if c["gold"] != "fut" else 0.; gu += du; fill("gold", du, z, t); ng += 1
        E[t] = cash + (pos["coin"] + pos["etf"]) * p + gval(); tot[t] = T["tax"]; maxexp = max(maxexp, (abs(tu.sum()) * p + gu * z) / E[t]); p0, g0 = p, z
    e = pd.Series(E, ix); pb = pd.Series(tot, ix).diff().fillna(tot[0])
    d = e[hr0]; tx = pd.Series(tot, ix)[hr0].diff().fillna(0); r = ((d + tx) / d.shift(1) - 1).dropna(); sm = r.copy(); prev = d.index[0]
    for (dt, x, eq) in paid:                                                              # tax of a year spread over that year's days
        k = (sm.index > prev) & (sm.index <= dt); sm[k] -= x / max(d[(d.index > prev) & (d.index <= dt)].mean(), 1e-9) / max(k.sum(), 1); prev = dt
    y = (ix[-1] - ix[0]).days / 365; chk = cap0 + sum(v for k, v in T.items() if k != "tax") - T["tax"] - E[-1]
    return dict(end=E[-1], cagr=100 * ((max(E[-1], 1e-9) / cap0) ** (1 / y) - 1), r=r, after=sm, vol=100 * r.std() * 365 ** .5, items=T, gap=chk, orders_btc=nbt / y, orders_gold=ng / y, turn=turn / y, maxexp=maxexp, dd=100 * float((e / e.cummax() - 1).min()), sharpe=r.mean() / r.std() * 365 ** .5, paid=paid, years=y)

# ------------------------------------------------------------------ tax cases (hypothetical)
def india(perp="vda", rate=.312, vda=.312, lt=.13, tokengold=False, goldbus=False, company=False):
    st = dict(spec=[], g=0., bus=[])
    def use(L, n, y, yrs):
        L[:] = [(a, v) for a, v in L if y - a <= yrs]
        if n < 0: L.append((y, -n)); return 0.
        for i, (a, v) in enumerate(L): k = min(v, n); n -= k; L[i] = (a, v - k)
        L[:] = [(a, v) for a, v in L if v > 1e-9]; return n
    def f(ev, per, when, last):
        y = when.year; S = lambda k, c=lambda d: True: sum(e[1] for e in ev if e[0] == k and c(e[3] / 4)); win = lambda k: sum(max(e[1], 0) for e in ev if e[0] == k); fee = lambda k: per["fee"].get(k, 0.); t = vda * win("coin"); other = per["interest"]; pn = S("perp") + S("dfut") - fee("perp") - fee("dfut") + per["fund"] + per["dfin"]
        if perp == "vda": t += vda * (win("perp") + win("dfut")) + rate * max(per["fund"] + per["dfin"], 0)
        elif perp == "spec": t += rate * use(st["spec"], pn, y, 4)
        else: st["now"] = pn
        if tokengold: t += vda * win("gold"); s = l = 0.
        elif goldbus: t += rate * use(st["bus"], S("gold") - fee("gold") + per["gfin"], y, 8); s = l = 0.
        else: s = S("gold", lambda d: d <= 365) - fee("gold"); l = S("gold", lambda d: d > 365)
        s += S("etf", lambda d: d <= 730) - fee("etf"); l += S("etf", lambda d: d > 730)
        if s < 0 < l: k = min(-s, l); s += k; l -= k
        if perp == "bus":                                                                 # a loss may reduce the year's other income, then is carried 8 years against business profit
            pn = st["now"]
            if pn < 0:
                k = min(-pn, max(other, 0)); other -= k; pn += k
                if s > 0: k = min(-pn, s); s -= k; pn += k
                if l > 0: k = min(-pn, l); l -= k; pn += k
            t += rate * use(st["bus"], pn, y, 8)
        for _ in (0,):
            if s > 0: k = min(s, st["g"]); s -= k; st["g"] -= k
            if l > 0: k = min(l, st["g"]); l -= k; st["g"] -= k
        if s < 0: st["g"] -= s; s = 0
        return t + rate * max(s, 0) + lt * max(l, 0) + rate * max(other, 0)
    return f
def net(rate):
    st = dict(l=0.)
    def f(ev, per, when, last):
        x = sum(e[1] for e in ev) - sum(per["fee"].values()) + per["fund"] + per["dfin"] + per["gfin"] + per["interest"] - st["l"]
        if x < 0: st["l"] = -x; return 0.
        st["l"] = 0.; return rate * x
    return f
CASES = {"ZERO": None, "IN-VDA": lambda **k: india("vda", **k), "IN-SPEC": lambda **k: india("spec", **k), "IN-BUS": lambda **k: india("bus", **k), "IN-CO": lambda **k: india("spec", rate=.25168, vda=.3432, lt=.143, **k), "NET15": .15, "NET20": .20, "NET30": .30}
def after(case, gold="fund", **kw):
    if case == "ZERO": return run(gold=gold, **kw)
    if case.startswith("NET"): return run(gold=gold, tax=net(CASES[case]), taxmonth=1, **kw)
    return run(gold=gold, tax=CASES[case](tokengold=gold == "token", goldbus=gold == "fut"), **kw)
def deferred(r, t, cap0=10000.): e = r["end"] - t * max(r["end"] - cap0, 0); return 100 * ((e / cap0) ** (1 / r["years"]) - 1)
def scale(vol, **kw):
    """Multiplier that gives the wanted volatility."""
    k = 1.
    for _ in range(3): k *= vol / run(**kw | dict(k=k))["vol"]
    return k
def boot(x, L=91, B=4000, seed=1):
    x = np.asarray(x, float); n = len(x); C = np.r_[0, np.cumsum(x)]; i = np.random.default_rng(seed).integers(0, n - L + 1, (B, n // L)); s = 36500 * (C[i + L] - C[i]).sum(1) / (n // L * L); m = 36500 * x.mean(); s -= s.mean(); return dict(est=m, se=float(s.std()), lo=m - float(np.quantile(s, .95)), hi=m - float(np.quantile(s, .05)), p=float((s >= m).mean()))
def diff(a, b, key="after"): j = pd.concat([a[key], b[key]], axis=1).dropna(); return boot((j.iloc[:, 0] - j.iloc[:, 1]).values)
