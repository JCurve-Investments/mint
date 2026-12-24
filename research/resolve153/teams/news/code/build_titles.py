"""Rebuild Project 226's 8,573 events with titles (kept outside the repository) and the veto count of similar past events. No outcome is printed."""
import sys; from nw import *
r0 = pd.read_parquet(f"{W}/ev_btc.parquet")
import nw
K = {}
_ev = nw.events
def ev2(h, a): E = _ev(h, a); K["E"] = E; return E
nw.events = ev2
_c = nw.call
AG = []
def call2(rule, d1, sc, w=1.5):
    if rule == "": AG.append((int((np.abs(d1) >= .1).sum()), int((d1 >= .1).sum())))
    return _c(rule, d1, sc, w)
nw.call = call2
pd.DataFrame.to_parquet_ = pd.DataFrame.to_parquet
r = nw.build_btc(tag="r153tmp")
t = {}; 
for e in K["E"]: t.setdefault(pd.Timestamp(e["t"]), []).append((e["f"], e["title"], e["src"][0][1]))
print(len(r), len(r0), (r.side.values == r0.side.values).mean() if len(r) == len(r0) else None, (r.i.values == r0.i.values).mean() if len(r) == len(r0) else None)
T = []
used = {}
for q in r.itertuples():
    c = [x for x in t[q.t0] if x[0] == q.f]; k = used.get((q.t0, q.f), 0); used[(q.t0, q.f)] = k + 1; T.append(c[min(k, len(c) - 1)][1])
r["title"] = T; r["n_votes"] = [a for a, _ in AG]; r["n_up"] = [u for _, u in AG]; os.makedirs(f"{RAW}/r153_news", exist_ok=True); r.to_parquet(f"{RAW}/r153_news/ev_titles.parquet"); os.remove(f"{W}/ev_r153tmp.parquet")
