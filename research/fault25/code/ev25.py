"""MINT's Bitcoin news calls rebuilt with true headline times (Tehran stamps put back to UTC). Writes ev_true.parquet outside the repository."""
import sys; sys.path[:0] = ["/home/user/mint/research/p226/teams/news", "/home/user/mint/research/final109/teams/news/code"]
import nw, os; from shift import true
_h = nw.heads
def heads2(): h = _h(); h["t"] = true(h.t); h["t"] = h.t.astype("datetime64[s]"); return h[h.t < nw.END].sort_values("t").reset_index(drop=True)
if __name__ == "__main__":
    h = heads2(); os.makedirs(f"{nw.RAW}/f25", exist_ok=True); r = nw.build_btc(h, tag="f25tmp"); os.replace(f"{nw.W}/ev_f25tmp.parquet", f"{nw.RAW}/f25/ev_true.parquet"); print(len(h), len(r), r.made.min(), r.made.max())
