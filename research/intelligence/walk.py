"""The learner, its frozen twin and its controls over rows, in order. Used on the past, in made-up worlds and (row by row) on new days."""
import json, os, sys
import numpy as np
import learner as L

HERE = os.path.dirname(os.path.abspath(__file__))
PLACEBO_SHIFT = 400


def placebo_rows(R):
    """Same gains and costs, but the situations of 400 rows earlier: a learner with nothing true to learn. 'always' becomes every other 50 rows."""
    out = []
    for j in range(PLACEBO_SHIFT, len(R)):
        a, b = R[j - PLACEBO_SHIFT], R[j - PLACEBO_SHIFT - 1] if j > PLACEBO_SHIFT else R[0]
        out.append(R[j] | dict(cond=a["cond"] | dict(always=j // 50 % 2 == 0), prev_cond=b["cond"] | dict(always=(j - 1) // 50 % 2 == 0)))
    return out


def walk(R, ppy, S=None):
    """Size for row j is fixed after row j-2 is learned. Returns shadow less frozen, per row, and the learner."""
    S = S or L.new(ppy)
    x, sizes = np.zeros(len(R)), np.ones(len(R))
    m0 = w0 = 0.
    wait = None
    m0 = 1.
    for j, r in enumerate(R):
        m = L.size(S, r["cond"])                          # S knows rows up to j-2 here: row j-1 is still in `wait`
        x[j] = L.shadow_gain(m, m0, r["gain"], r["weight"], w0, r["finance"], r["unit_cost"])
        sizes[j] = m
        m0, w0 = m, r["weight"]
        if wait: L.learn(S, **wait)
        wait = r
    L.learn(S, **wait)
    return x, sizes, S


def fixed(R, sizes):
    """No learning: the frozen book times the shadow's own average size so far (weighted by what was held)."""
    a = b = 0.; m0 = 1.; w0 = 0.; x = np.zeros(len(R)); f = 1.
    for j, r in enumerate(R):
        if r["weight"] > 0 and w0 == 0: f = a / b if b else 1.      # renewed at each new trade
        x[j] = L.shadow_gain(f, m0, r["gain"], r["weight"], w0, r["finance"], r["unit_cost"])
        a += sizes[j] * r["weight"]; b += r["weight"]; m0, w0 = f, r["weight"]
    return x


def fall(x):
    e = np.cumprod(1 + x); return float((1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max())


def table(R, ppy):
    g = np.array([r["gain"] - r["weight"] * r["finance"] for r in R])
    x, m, S = walk(R, ppy)
    P = placebo_rows(R); y, _, SP = walk(P, ppy); y = np.r_[np.zeros(len(R) - len(P)), y]
    out = {}
    for n, d in (("frozen", 0 * g), ("adaptive", x), ("learner without information", y), ("fixed smaller size", fixed(R, m))):
        q = g + d
        out[n] = dict(points_a_year=round(100 * q.mean() * ppy, 2), sharpe=round(q.mean() / q.std() * ppy ** .5, 3), worst_fall=round(100 * fall(q), 1),
                      difference=round(100 * d.mean() * ppy, 2), difference_error=round(100 * d.std() * ppy / len(d) ** .5, 2))
    return out, S, x


if __name__ == "__main__":
    import stream
    A = stream.past(*sys.argv[1:3]); o = {}
    for a, ppy in (("btc", 365), ("gold", 252)):
        t, S, x = table(A[a], ppy)
        o[a] = dict(rows=len(A[a]), first=A[a][0]["date"], last=A[a][-1]["date"], accounts=t, journal=S["journal"],
                    evidence={k: dict(zip(("chance", "expected_points"), (round(v, 4) for v in L.belief(S, z)))) | dict(acted=z["acts"], trades=z["trades"], kept=round(L.kept(S, k), 3)) for k, z in S["lessons"].items()})
        print(a, json.dumps(t, indent=1)); [print("  ", j["date"], j["lesson"], j["event"], j["why"], j["chance"], j["expected_points"], j["trial_gain"], j["size"]) for j in S["journal"]]
        [print("     ", k, v) for k, v in o[a]["evidence"].items()]
    json.dump(o, open(f"{HERE}/out/past_learning.json", "w"), indent=1)
