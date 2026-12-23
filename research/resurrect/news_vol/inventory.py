"""What option data is held; no profit is computed. usage: inventory.py"""
import io, tarfile
from nv import *
t = tarfile.open("/mnt/project-files/hyb2_raw/deribit_btc_option_trades_2024-11-21_2025-06-30.tar"); R = []; cols = None
for m in t:
    if not m.name.endswith("parquet"): continue
    x = pd.read_parquet(io.BytesIO(t.extractfile(m).read())); cols = list(x.columns); day = pd.Timestamp(m.name[-18:-8]); assert day < END; p = x.instrument_name.str.split("-", expand=True); x["cp"], x["k"] = p[3], p[2].astype(float); x["e"] = pd.to_datetime(p[1], format="%d%b%y") + pd.Timedelta(hours=8); tm = pd.to_datetime(x.timestamp, unit="ms")
    for lab, lo, hi in (("week", 5, 9), ("month", 20, 40)):
        w = x[((x.e - day) / D).between(lo, hi) & (tm.dt.hour < 1)]; S = x.index_price.iloc[0]; ok = []
        for cp, side, a, b in (("P", "sell", .95, .985), ("P", "buy", .85, .935), ("C", "sell", 1.015, 1.05), ("C", "buy", 1.065, 1.15)): q = w[(w.cp == cp) & (w.k / S).between(a, b)]; ok.append((len(q[q.direction == side]) > 0, len(q[q.direction == "buy"]) > 0 and len(q[q.direction == "sell"]) > 0))
        R.append((lab, day, all(o[0] for o in ok), all(o[1] for o in ok)))
r = pd.DataFrame(R, columns=["expiry", "day", "four", "both"]); save(HERE, "options_inventory", dict(fields=cols, has_bid_ask=False, days=int(r.day.nunique()), **{f"{k}: share of days where all four legs of a covered condor traded on the needed side within the hour": float(g.four.mean()) for k, g in r.groupby("expiry")}, **{f"{k}: ...and both sides traded, so a spread could even be guessed": float(g.both.mean()) for k, g in r.groupby("expiry")}))
