"""Streams Binance archive days, keeps only windows round the decision times. usage: python3 -I fetch.py <outdir> <days.json>  (nothing raw touches the disk)"""
import sys, json, os, io, zlib, struct, subprocess, datetime as dt, numpy as np, pandas as pd
U = "https://data.binance.vision/data/futures/um/daily"
def lines(url):
    """yields blocks of whole text lines"""
    p = subprocess.Popen(["curl", "-sf", "--retry", "3", url], stdout=subprocess.PIPE); h = p.stdout.read(30)
    if len(h) < 30: p.wait(); return
    n, e = struct.unpack("<HH", h[26:30]); p.stdout.read(n + e); d = zlib.decompressobj(-15); rest = b""
    while True:
        c = p.stdout.read(1 << 20)
        if not c: break
        rest += d.decompress(c); k = rest.rfind(b"\n") + 1
        if k: yield rest[:k]; rest = rest[k:]
        if d.eof: break
    p.stdout.read(); p.wait()
    if not d.eof: raise RuntimeError("cut off " + url)
    if rest: yield rest
def grab(kind, day, W, col, use, n):
    O = []
    for b in lines(f"{U}/{kind}/BTCUSDT/BTCUSDT-{kind}-{day}.zip"):
        if not b[:1].isdigit(): b = b[b.find(b"\n") + 1:]
        if not b: continue
        a = int(b[:b.find(b"\n")].split(b",")[col]); z = int(b[b.rfind(b"\n", 0, len(b) - 1) + 1:].split(b",")[col])
        if not any(a - 20000 < e and z + 20000 > s for s, e in W): continue
        d = pd.read_csv(io.BytesIO(b), header=None, usecols=use, names=range(n), engine="c"); t = d[col].values; k = np.zeros(len(t), bool)
        for s, e in W: k |= (t >= s) & (t < e)
        O.append(d[k])
    if not O: return None
    d = pd.concat(O); return d.sort_values([col, 0], kind="stable")
def day(D, L, out):
    f = f"{out}/{D}"
    if os.path.exists(f + ".q.parquet") and os.path.exists(f + ".t.parquet"): return "have"
    m = int(dt.datetime.fromisoformat(D + "T00:00+00:00").timestamp() * 1000); W = [(m + s * 60000 - 600000, m + s * 60000 + 6000000) for s in L]     # 10 min before to 100 min after
    q = grab("bookTicker", D, W, 5, [0, 1, 2, 3, 4, 5], 7)
    if q is None: return "no book"
    t = grab("aggTrades", D, W, 5, [0, 1, 2, 5, 6], 7)
    if t is None: return "no trades"
    b = q[5].values // 100; q = q[np.r_[b[1:] != b[:-1], True]]
    Q = pd.DataFrame(dict(t=q[5].values, b=np.round(q[1].values * 10).astype("i4"), a=np.round(q[3].values * 10).astype("i4"), bq=q[2].values.astype("f4"), aq=q[4].values.astype("f4")))
    s = t[6].astype(str).str.lower().values == "true"; T = pd.DataFrame(dict(t=t[5].values, p=np.round(t[1].values * 10).astype("i4"), q=t[2].values.astype("f4"), sell=s))
    for x, n in ((Q, "q"), (T, "t")): x.to_parquet(f"{f}.{n}.tmp"); os.replace(f"{f}.{n}.tmp", f"{f}.{n}.parquet")
    return f"{len(Q)} {len(T)}"
if __name__ == "__main__":
    out, J = sys.argv[1], json.load(open(sys.argv[2])); os.makedirs(out, exist_ok=True)
    for D, L in J:
        try: r = day(D, L, out)
        except Exception as e: r = f"error {e!r}"
        print(dt.datetime.now().strftime("%H:%M:%S"), D, r, flush=True)
