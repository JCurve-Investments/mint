"""TECH-1 chart-pattern engine: 16 formations from causal turning points. Everything at bar t uses closes up to t only.
Turning points: a high (low) is confirmed when the close has fallen (risen) by k average true ranges from it; k = 1.5 and 3.
Geometry (written for upside formations; downside ones are the same rules on the mirrored price). h = height of the shape, prior = move before the shape's first point over max(20, shape length) bars, in random-walk units.
  double bottom   two lows within .25h, prior down                        line = high between
  triple bottom   three lows within .3h, two highs within .4h, prior down line = higher high
  inverted H&S    middle low below both others by .2h, shoulders within .35h, neck within .4h, prior down   line = neck line
  ascending tri.  highs within .2h, lows rising by > .25h, prior up       line = higher high
  symmetrical     highs falling and lows rising by > .15h each, prior up   line = falling highs
  falling wedge   both falling, high line at least 1.3x steeper; prior down = reversal ("falling wedge"), prior up = continuation ("bullish wedge")  line = falling highs
  flag            pole of >= 5 true ranges in <= 15 bars, then 4-20 bars drifting against it, giving back less than half; line = top of the channel
Stage 1 = shape complete (last point confirmed). Stage 2 = first close beyond the line within one shape length (max 60 bars); a close beyond the other side first = wrong-way break."""
import numpy as np
from numba import njit
NAMES = ["ascending triangle", "bullish wedge", "bullish flag", "bullish symmetrical triangle", "double bottom", "triple bottom", "inverted head and shoulders", "falling wedge", "descending triangle", "bearish wedge", "bearish flag", "bearish symmetrical triangle", "double top", "triple top", "head and shoulders", "rising wedge"]   # +8 = the mirror image
COLS = ["pat", "dir", "t1", "t2", "brk", "k", "length", "height", "quality", "since_last", "prior"]     # brk: +1 textbook side, -1 wrong side, 0 none (t2 = -1)
@njit(cache=True)
def _run(x, atr, k, out, n0, sgn, maxlen, no_break_filter):
    """x: log closes (mirrored if sgn = -1). Returns number of rows."""
    T = len(x); pi = np.zeros(T, np.int64); pv = np.zeros(T); m = 0; up = True; ext = 0; n = n0; last = np.full(8, -999)
    act = np.zeros((64, 12)); na = 0                                    # active shapes: pat, t1, i1, v1, i2, v2 (upper line), low, expiry, first, height, quality, prior
    for t in range(1, T):
        if not np.isfinite(atr[t]) or atr[t] <= 0:
            ext = t; m = 0; na = 0; continue
        new = False
        if up:
            if x[t] > x[ext]: ext = t
            elif x[ext] - x[t] > k * atr[t]: pi[m] = ext; pv[m] = x[ext]; m += 1; up = False; ext = t; new = True
        else:
            if x[t] < x[ext]: ext = t
            elif x[t] - x[ext] > k * atr[t]: pi[m] = ext; pv[m] = x[ext]; m += 1; up = True; ext = t; new = True
        if new and m >= 4:
            lowlast = up                                                 # the point just confirmed is a low
            cand = np.zeros((6, 9)); nc = 0                              # pat, i1, v1, i2, v2, low, first, height, quality
            if lowlast:
                a, b, c, d = pv[m-1], pv[m-2], pv[m-3], pv[m-4]; ia, ib, ic, id_ = pi[m-1], pi[m-2], pi[m-3], pi[m-4]
                h = b - .5 * (a + c)
                if h > 0 and abs(a - c) <= .25 * h: cand[nc] = np.array([4., ic, b, ib, b, min(a, c), ic, h, 1 - abs(a - c) / h]); nc += 1
                if m >= 5:
                    e = pv[m-5]; ie = pi[m-5]; lo, hi = min(a, c, e), max(b, d); H = hi - lo
                    if H > 0 and max(a, c, e) - lo <= .3 * H and abs(b - d) <= .4 * H: cand[nc] = np.array([5., ie, hi, ib, hi, lo, ie, H, 1 - (max(a, c, e) - lo) / H]); nc += 1
                    H = .5 * (b + d) - c
                    if H > 0 and c < min(a, e) - .2 * H and abs(a - e) <= .35 * H and abs(b - d) <= .4 * H: cand[nc] = np.array([6., id_, d, ib, b, c, ie, H, 1 - abs(a - e) / H]); nc += 1
                hs2, hs1, ls2, ls1 = b, d, a, c; ih2, ih1, il2, il1 = ib, id_, ia, ic; first = id_
            else:
                hs2, hs1, ls2, ls1 = pv[m-1], pv[m-3], pv[m-2], pv[m-4]; ih2, ih1, il2, il1 = pi[m-1], pi[m-3], pi[m-2], pi[m-4]; first = il1
            H = max(hs1, hs2) - min(ls1, ls2)
            if H > 0:
                dh, dl = hs2 - hs1, ls2 - ls1; sh, sl = dh / (ih2 - ih1), dl / (il2 - il1); lo = min(ls1, ls2)
                if abs(dh) <= .2 * H and dl > .25 * H: cand[nc] = np.array([0., ih1, max(hs1, hs2), ih2, max(hs1, hs2), ls2, first, H, 1 - abs(dh) / H]); nc += 1
                if dh < -.15 * H and dl > .15 * H: cand[nc] = np.array([3., ih1, hs1, ih2, hs2, ls2, first, H, 1 - abs(abs(dh) - abs(dl)) / H]); nc += 1
                if dh < -.1 * H and dl < -.05 * H and sh < 1.3 * sl: cand[nc] = np.array([1., ih1, hs1, ih2, hs2, lo, first, H, min(sl / sh, 1.)]); nc += 1
            for q in range(nc):
                f = int(cand[q, 6]); L = t - f
                if L < 8 or L > maxlen: continue
                b0 = max(20, L); 
                if f - b0 < 0: continue
                pr = (x[f] - x[f - b0]) / (atr[f] * np.sqrt(b0) * .7) if np.isfinite(atr[f]) and atr[f] > 0 else 0.       # one true range is about 1/.7 daily standard deviations
                p = int(cand[q, 0])
                if p in (4, 5, 6):
                    if pr > -.5: continue
                elif p == 1:
                    if pr < -.5: p = 7
                    elif pr < .5: continue
                elif pr < .5: continue
                if na < 64: act[na] = np.array([float(p), t, cand[q, 1], cand[q, 2], cand[q, 3], cand[q, 4], cand[q, 5], t + min(60, L), f, cand[q, 7] / atr[t], cand[q, 8], pr]); na += 1
        # flag: found afresh each bar, stage 1 on the bar it first qualifies
        j = -1
        lo_ = max(0, t - 20)
        if t > 40:
            j = lo_
            for i in range(lo_, t - 3):
                if x[i] >= x[j]: j = i
            if t - j >= 4 and t - last[2] > 10:
                s = j
                for i in range(max(0, j - 15), j):
                    if x[i] < x[s]: s = i
                pole = x[j] - x[s]; seg = x[j:t + 1]; mn = seg.min()
                if s < j and np.isfinite(atr[s]) and atr[s] > 0 and pole >= 5 * atr[s] and x[t] <= x[j] and x[j] - mn <= .5 * pole:
                    nn = t - j; sx = 0.; sy = 0.; sxx = 0.; sxy = 0.
                    for i in range(1, nn + 1): sx += i; sy += x[j + i]; sxx += i * i; sxy += i * x[j + i]
                    sl = (nn * sxy - sx * sy) / (nn * sxx - sx * sx); ic0 = (sy - sl * sx) / nn
                    if sl <= 0:
                        r = -1e9
                        for i in range(1, nn + 1): r = max(r, x[j + i] - ic0 - sl * i)
                        if na < 64: act[na] = np.array([2., t, j, ic0 + r, t, ic0 + r + sl * nn, mn - .1 * pole, t + 15, s, pole / atr[t], 1 - (x[j] - mn) / pole, (x[s] - x[max(0, s - 20)]) / (atr[s] * 3.1)]); na += 1; last[2] = t
        z = 0
        for q in range(na):                                              # breaks (a shape can break on the bar that completes it)
            A = act[q]; ln = A[3] + (A[5] - A[3]) * (t - A[2]) / max(A[4] - A[2], 1.); br = 0
            if x[t] > ln: br = 1
            elif x[t] < A[6]: br = -1
            if br != 0 or t >= A[7]:
                p = int(A[0])
                if n < len(out): out[n] = np.array([p + (0 if sgn > 0 else 8), float(sgn), A[1], float(t) if br != 0 else -1., float(br), k, A[1] - A[8], A[9], A[10], float(t - A[1]), A[11]]); n += 1
            else: act[z] = A.copy(); z += 1
        na = z
    for q in range(na):
        if n < len(out): A = act[q]; out[n] = np.array([A[0] + (0 if sgn > 0 else 8), float(sgn), A[1], -1., 0., k, A[1] - A[8], A[9], A[10], float(T - 1 - A[1]), A[11]]); n += 1
    return n
def atr_of(h, l, c, hl=20):
    """Average true range of log prices, exponentially weighted, known at each close."""
    pc = np.r_[np.nan, c[:-1]]; tr = np.nanmax(np.c_[h - l, np.abs(h - pc), np.abs(l - pc)], axis=1); a = 1 - .5 ** (1 / hl); o = np.full(len(c), np.nan)
    if len(c) < 41: return o
    s = np.mean(tr[1:21])
    for i in range(21, len(c)): s = (1 - a) * s + a * tr[i]; o[i] = max(s, 1e-5)
    o[:40] = np.nan; return o
def detect(h, l, c, scales=(1.5, 3.), maxlen=120):
    """All shapes; h, l, c are log prices. The same formation found again within 10 bars (either scale) counts once, the first one."""
    a = atr_of(h, l, c); R = []
    for k in scales:
        for s in (1, -1): out = np.zeros((20000, 11)); n = _run(s * c, a, k, out, 0, s, maxlen, 0); R.append(out[:n])
    R = np.concatenate(R); flag = np.isin(R[:, 0], (2, 10)); R = R[~(flag & (R[:, 5] == scales[-1]))]; return dedupe(R)
def dedupe(R, gap=10):
    """Keeps the first of repeats, separately for shape completion (stage 1) and for breaks (stage 2). Adds two columns: keep1, keep2."""
    k1, k2 = np.zeros(len(R)), np.zeros(len(R)); last = {}
    for i in np.argsort(R[:, 2], kind="stable"):
        if R[i, 2] - last.get(R[i, 0], -999) > gap: k1[i] = 1; last[R[i, 0]] = R[i, 2]
    last = {}; b = np.flatnonzero(R[:, 3] >= 0)
    for i in b[np.argsort(R[b, 3], kind="stable")]:
        key = (R[i, 0], R[i, 4])
        if R[i, 3] - last.get(key, -999) > gap: k2[i] = 1; last[key] = R[i, 3]
    return np.c_[R, k1, k2]
