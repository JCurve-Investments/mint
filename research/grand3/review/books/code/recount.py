"""Independent recount of CORE, CORE without SHRIX, GROWTH and the 60% account from the same raw inputs (research data 2020 to June 2025), written from RULES.md without the program's classes. usage: python3 -B recount.py <folder with mix.py>"""
import sys, importlib.util, json, math, statistics
sys.dont_write_bytecode = True; from datetime import date, timedelta
R3 = "/home/user/w/r/research/grand3/forward_mix/"; s = importlib.util.spec_from_file_location("rp", R3 + "replay.py"); P = importlib.util.module_from_spec(s); s.loader.exec_module(P)
s = importlib.util.spec_from_file_location("mixx", sys.argv[1] + "/mix.py"); M = importlib.util.module_from_spec(s); s.loader.exec_module(M); M.WARM = P.M.WARM
K, live = P.inputs(); A, Z = date(2021, 1, 1), date(2025, 6, 29); one = timedelta(1); M.WARM = 700
W = list(M.walk(K, A, Z, live)); prog = {}; [prog.setdefault(r["book"], []).append(float(r["equity"])) for r in W]
raw = K.d; val = lambda k, key, sym="": float(raw[k][str(key), sym]["value"]) if (str(key), sym) in raw.get(k, {}) and raw[k][str(key), sym]["value"] != "" else None
def bill(d):
    while True:
        d -= one; v = val("bill", d)
        if v is not None: return v / 100
gold = sorted((k[0], json.loads(r["extra"])["note"], float(r["value"]), json.loads(r["extra"])["v"]) for k, r in raw["gold"].items()); dec = sorted((k[0], k[1], float(r["value"]), json.loads(r["extra"])["v"]) for k, r in raw["dec"].items())
crash = {}; [crash.__setitem__(json.loads(r["extra"])["day"], crash.get(json.loads(r["extra"])["day"], 0) + float(r["value"])) for r in raw["crash"].values()]
def ew(p):
    v = None
    for a, b in zip(p, p[1:]): v = (b / a - 1) ** 2 if v is None else v * .5 ** (1 / 20) + (b / a - 1) ** 2 * (1 - .5 ** (1 / 20))
    return v ** .5
def core(shrix):
    c = dict(btc=3000., gold=3000., res=2000., cat=1000., crash=1000.); n = dict(tb=0, g=0, s=0., rb=[0, 0], rr=[0, 0]); px = {}; out = []; h = 0.; e = pk = 1.; prev16 = None; low0 = False; want = {"btc": None, "gold": None}; month = None; on = act = False; prem = []; low = False
    d = A - timedelta(700); p15 = []
    while d < A:
        p15.append(val("ny", d, "15"))
        if live(d) and val("px", d, "BTC=F") and (M.expiry(d) - d).days >= 5: prem.append((val("px", d, "BTC=F") / val("ny", d, "16") - 1) * 365 / (M.expiry(d) - d).days)
        d += one
    while d <= Z:
        tot0 = value(c, n, px); rb = (bill(d) - .001) / 365
        for k in ("btc", "gold", "res", "cat"): c[k] *= 1 + rb
        c["crash"] += tot0 * crash.get(str(d), 0.); p15.append(val("ny", d, "15")); p16 = val("ny", d, "16")
        if prev16: e *= 1 + h * (p16 / prev16 - 1); pk = max(pk, e)
        prev16 = p16
        if live(d):
            half = getattr(M, "half", lambda d: False)(d); v = ew(p15[-300:]); low = p15[-1] < sum(p15[-200:]) / 200
            if not half:
                w = min(min(1, .4 / (v * 365 ** .5)) * (.5 if low else 1) * (.5 if e < .85 * pk else 1), .85) if p15[-1] > p15[-31] else 0
                if (w == 0 < h) or abs(w - h) > .2 or (low != low0 and w != h): h = w
                low0 = low
            act = on; days = (M.expiry(d) - d).days
            if days >= 5 and val("px", d, "BTC=F"): prem.append((val("px", d, "BTC=F") / p16 - 1) * 365 / days)
            m = statistics.median(prem[-5:]); on = (m >= bill(d)) if on else m > .1
            for y in ("IBIT", "BITI", "GLDM", "SHRIX"): px[y] = val("px", d, y)
            c["cat"] += n["s"] * json.loads(raw["px"][str(d), "SHRIX"]["extra"] or "{}").get("div", 0.); g = [z for z in gold if z[0] <= str(d) and z[1] < str(d)][-1]; new = month != (d.year, d.month); month = (d.year, d.month)
            if new:
                T = value(c, n, px); hold = dict(btc=n["tb"] * px["IBIT"] + n["rb"][0] * px["IBIT"] + n["rb"][1] * px["BITI"], gold=n["g"] * px["GLDM"], res=n["rr"][0] * px["IBIT"] + n["rr"][1] * px["BITI"], cat=n["s"] * px["SHRIX"], crash=0)
                for k, x in dict(btc=.3, gold=.3, res=.2, cat=.1, crash=.1).items(): c[k] = x * T - hold[k]
            def swap(k, key, i, y, usd, rate):
                old = n[key] if i is None else n[key][i]; q = math.floor(usd / px[y] + 1e-9); c[k] -= (q - old) * px[y] + abs(q - old) * px[y] * rate
                if i is None: n[key] = q
                else: n[key][i] = q
            if new or want["btc"] != h:
                if n["rb"][1]: swap("btc", "rb", 0, "IBIT", 0, .0005); swap("btc", "rb", 1, "BITI", 0, .0005)
                swap("btc", "tb", None, "IBIT", h * (c["btc"] + n["tb"] * px["IBIT"] + n["rb"][0] * px["IBIT"]), .0005 + .02 * v); want["btc"] = h
            if new or want["gold"] != g[2]: swap("gold", "g", None, "GLDM", g[2] * (c["gold"] + n["g"] * px["GLDM"]), .0032 + .02 * g[3]); want["gold"] = g[2]
            if new and shrix: q = math.floor((c["cat"] + n["s"] * px["SHRIX"]) / px["SHRIX"] * 1000) / 1000; c["cat"] -= (q - n["s"]) * px["SHRIX"]; n["s"] = q
            for k, key in (("btc", "rb"), ("res", "rr")):
                a, b = n[key][0] * px["IBIT"], n[key][1] * px["BITI"]
                if act:
                    pot = c[k] + a + b
                    if (not b and pot > 100) or (new and k == "res") or (b and abs(a - b) > .05 * (a + b) + 60):
                        for i, y in sorted(((0, "IBIT"), (1, "BITI")), key=lambda z: -(a, b)[z[0]]): swap(k, key, i, y, pot / 2 * .999, .0005)
                elif a or b: swap(k, key, 0, "IBIT", 0, .0005); swap(k, key, 1, "BITI", 0, .0005)
        out.append(value(c, n, px)); d += one
    return out
def value(c, n, px): return sum(c.values()) + (n["tb"] + n["rb"][0] + n["rr"][0]) * px.get("IBIT", 0) + (n["rb"][1] + n["rr"][1]) * px.get("BITI", 0) + n["g"] * px.get("GLDM", 0) + n["s"] * px.get("SHRIX", 0)
def logs(src, w, model, idle, cr):
    a, q = 1e4 * w, 1e4 * (1 - w); d = A; out = []
    while d <= Z:
        if d.day == 1 and d > A:
            L = [z for z in dec if z[1] == model and z[0] <= f"{d}T00"][-4:]; wb = sum(z[2] for z in L) / 4; vb = sum(z[3] for z in L) / 4; g = [z for z in gold if z[0] < str(d)][-1]; t = w * (a + q); cost = abs(t - a) * (.5 * wb * (.0008 + .02 * vb) + .5 * g[2] * (.0032 + .02 * g[3])); q += a - t; a = t - cost
        E = a + q; a *= 1 + val(src, d); q += (q * (bill(d) - .001) / 365 if idle else 0) + (E * crash.get(str(d), 0) if cr else 0); out.append(a + q); d += one
    return out
for name, x in (("CORE", core(1)), ("CORE without SHRIX", core(0)), ("GROWTH", logs("l2", .9, M.L2["new"], 0, 1)), ("60% Best MINT + T-bills", logs("v1", .6, M.V1["mint"], 1, 0))):
    y = prog[name]; print(f"{name:26s} days {len(x)}  end program {y[-1]:.2f}  mine {x[-1]:.2f}  largest gap ${max(abs(a - b) for a, b in zip(x, y)):.4f}")
