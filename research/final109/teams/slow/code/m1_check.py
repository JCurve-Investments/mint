"""Check of L2 after looking: is it only being long while shares rise? Subtract each position's own past average; also split in time and lag one more quarter."""
from common import *
o = {}
for lag in (3, 6):
    N, N0 = {}, {}
    for c in "AU CA DK JP KR NZ NO ZA SE CH GB".split():
        m1, s = (fr(k) for k in (f"MANMM101{c}M189S", f"SPASTT01{c}M661N")); s = s[s.index <= m1.index[-1] + 120 * D]; x = np.log(m1).diff(3); z = ((x - x.shift(1).rolling(36, min_periods=18).mean()) / x.shift(1).rolling(36, min_periods=18).std()).clip(-2.5, 2.5); r = s.pct_change(); v = r.rolling(12, min_periods=6).std(); h = (z * .10 / 12 ** .5 / v).clip(-1.5, 1.5).rolling(3, min_periods=1).mean().shift(lag); ex = r - r.shift(1).expanding(24).mean(); q = h * r; q0 = (h * ex); N[c] = q / q.std(); N0[c] = q0 / q0.std()
    for n, X in (("plain", N), ("drift removed", N0)):
        a = pd.DataFrame(X).mean(axis=1).dropna(); e = lambda w: float(b._sums([w.values], 12, 3000, 5)[0].std() * 12 ** .5); f = lambda w: (round(float(w.mean() * 12 ** .5), 3), round(e(w), 3)); o[f"{n}, lag {lag}"] = dict(all=f(a), to_1989=f(a[:"1989"]), y1990_2012=f(a["1990":"2012"]), from_2013=f(a["2013":])); print(lag, n, o[f"{n}, lag {lag}"])
dump("M1check", o)
