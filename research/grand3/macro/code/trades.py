"""Trades of the 21-session rule in many markets, with clues at entry and every target. usage: trades.py [shares]"""
import sys
from clues import *
SH = "shares" in sys.argv
def side(m):  # class by which the macro clues are signed
    if m in ("ZB=F", "ZN=F", "ZF=F", "ZT=F", "TLT"): return "bond", 2e-4
    if m.endswith("=X") or m in ("6A=F", "6B=F", "6C=F", "6E=F", "6J=F", "6M=F", "6N=F", "6S=F"): return "fx", 2e-4
    if m in ("GC=F", "SI=F", "GLD"): return "gold", 5e-4
    if m in IND: return "ind", 5e-4
    if m.endswith("=F"): return "farm", 5e-4
    return "index", 3e-4 if m[0] == "^" else 5e-4
def usd(m):  # +1 foreign currency priced in dollars, -1 dollar priced in foreign, 0 cross
    return 1 if m.endswith("=F") or m == "NZDUSD=X" else -1 if m.startswith("USD") else 0
def build():
    d = pd.read_parquet(Y, columns=["m", "kind"]).drop_duplicates("m").set_index("m").kind; ms = [m for m in d.index if (d[m] == "share") == SH and m not in ("^VIX", "^IRX", "DX-Y.NYB", "GLD", "SI=F") or (not SH and m == "SI=F")]
    P = yahoo(ms, "adj"); RR = pd.concat([clean(P[[m for m in ms if side(m)[0] == "fx"]], .12), clean(P[[m for m in ms if side(m)[0] != "fx"]], .35)], axis=1) if not SH else clean(P, .4)
    RR = RR.clip(-.5, .5); RR.loc[:, [m for m in RR if m.endswith("=F")]] = RR[[m for m in RR if m.endswith("=F")]].clip(-.25, .25)
    if not SH:
        for m in [m for m in RR if side(m)[0] == "fx"]: RR[m + "~"] = -RR[m]                     # other side of a currency
    stale = RR.abs().rolling(20).median() == 0; RR = RR.mask(stale & RR.eq(0))
    z, _ = spf_daily(); s3 = surprise_index(); us2 = day("DGS2", 10).ffill(); u = past_z(us2 - us2.shift(260), 750); liq = liquidity(); liq[:"2008-12-31"] = np.nan
    vix = np.log(day("VIXCLS", 10).ffill()); VX = dict(vix=vix - vix.rolling(252).mean(), dvix=vix.diff(21)); T = []; ups = None
    logs = {m: np.log1p(RR[m].fillna(0)).cumsum() for m in RR}; live = {m: RR[m].notna() for m in RR}; UP = pd.DataFrame({m: (logs[m] > logs[m].shift(21)).where(live[m]) for m in RR if "~" not in m}).astype(float).mean(axis=1)
    cash = (day("DGS3MO", 10).ffill() / 25200).fillna(0).values
    for m in RR:
        b = m.rstrip("~"); cl, k = side(b); l = logs[m]; lv = live[m].values; v = swing(RR[m]); a = l.values; on = ((l > l.shift(21)) & live[m] & (live[m].rolling(300, min_periods=1).sum() >= 250)).values; f = 21 ** .5
        X = pd.DataFrame({"swing": np.log(v), "swing_ratio": np.log(RR[m].rolling(10, min_periods=5).std() / v), "r5": (l - l.shift(5)) / v / 5 ** .5, "r63": (l - l.shift(63)) / v / 63 ** .5, "r126": (l - l.shift(126)) / v / 126 ** .5, "r252": (l - l.shift(252)) / v / 252 ** .5, "high": (l - l.rolling(252, min_periods=200).max()) / v / 252 ** .5, "breadth": UP, **VX})
        sg = {"bond": -1, "fx": -usd(b) * (-1 if "~" in m else 1)}; g1, g3 = (z.G + z.I) / 2, (s3.G + s3.I.fillna(0)) / 2; e1, e3 = (z.G - z.I) / 2, (s3.G - s3.I.fillna(0)) / 2
        X["A1"] = {"index": e1, "ind": g1, "gold": (z.I - z.B) / 2, "farm": 0 * g1}.get(cl, g1 * sg.get(cl, 0)); X["A3"] = {"index": e3, "ind": g3, "gold": -s3.G, "farm": 0 * g3}.get(cl, g3 * sg.get(cl, 0))
        X["A2"] = u * {"index": -1, "gold": -1, "ind": 0, "farm": 0}.get(cl, sg.get(cl, 0)); X["A5"] = liq * {"bond": 0, "farm": 0, "fx": usd(b) * (-1 if "~" in m else 1)}.get(cl, 1); XV = X.values; vv = v.values
        n = len(a); i = 252; lx, lr = np.nan, 0.
        r1 = np.r_[0, np.diff(a)] - (cash if cl == "index" and b[0] != "^" or cl == "bond" and b == "TLT" else cash if b[0] == "^" else 0 * cash); q = np.cumsum(np.where(lv, r1, 0))
        while i < n - 2:
            if not (on[i] and not on[i - 1]) or not np.isfinite(vv[i]) or vv[i] < .0004: i += 1; continue
            j = i + 1
            while j < n - 1 and on[j]: j += 1
            e, x = i + 1, min(j + 1, n - 1)                                   # signals at closes i and j, trades at the next close
            path = q[e:x + 1] - q[e]; u1 = vv[i] * f; net = path[-1] - 2 * k; w = q[e:min(e + 127, n)] - q[e]; up, dn = np.flatnonzero(w >= u1), np.flatnonzero(w <= -u1); up, dn = up[0] if len(up) else 999, dn[0] if len(dn) else 999
            r = np.diff(path); T.append((m, cl, i, e, x, n - 1 == x, k / u1, vv[i], np.sign(q[min(e + 21, n - 1)] - q[e]) if e + 21 < n else np.nan, float(net > 0), net / u1, (path.max() + path.min()) / u1, np.nan if up == dn else float(up < dn), np.log(x - e), float(net / u1 > .5), path.min() / u1, np.sqrt((r ** 2).mean()) / vv[i], max(x, e + 21, e + min(up, dn, 126)), *XV[i], np.log(1 + i - lx) if lx == lx else 5., lr)); lx, lr = x, np.clip(net / u1, -2, 4); i = j
    TG = ["direction", "profit", "net", "updown", "goes_on", "length", "reward", "worst", "swing_in"]; XN = list(X) + ["since_last", "last_result"]
    T = pd.DataFrame(T, columns=["m", "cls", "i", "e", "x", "open", "k", "v", *TG, "known", *XN]); T["year"] = CAL[T.i].year; Q = pd.DataFrame({m: np.where(live[m], 1, 0) for m in RR}); return T, RR, XN, TG
if __name__ == "__main__":
    T, RR, XN, TG = build(); s = "sh" if SH else "mk"; T = T[T.x > T.e]; T.to_parquet(RUN + f"trades_{s}.parquet"); RR.to_parquet(RUN + f"trades_R_{s}.parquet"); print(len(T), T.m.nunique(), T.groupby("cls").net.agg(["size", "mean", "std"]).round(3)); print(T[TG].describe().round(3).to_string()); print(T[XN].isna().mean().round(3).to_dict()); print(T.groupby("year").size().to_dict())
