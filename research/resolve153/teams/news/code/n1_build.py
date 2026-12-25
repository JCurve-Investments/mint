"""MINT's forecasts rebuilt with the AI vote (my blind reading) and MINT's veto. Unread events get no call (side 0)."""
import sys; from nw import *; import nw
A = pd.read_csv("/home/user/mint/research/resolve153/teams/news/code/blind_answers.csv").set_index("row"); T = pd.read_parquet(f"{RAW}/r153_news/ev_titles.parquet"); n = len(T); ai = A.ai.reindex(range(n)).values
sh = np.where(ai > 0, T.n_up, T.n_votes - T.n_up) / np.maximum(T.n_votes, 1); veto = (T.n_votes.values >= 3) & (sh <= 1 / 3); fin = np.where(np.isnan(ai), 0, np.where(veto, T.side.values, ai)).astype(int); k = {"i": -1}; _c = nw.call
def call2(rule, d1, sc, w=1.5):
    if rule == "": return _c(rule, d1, sc, w)
    k["i"] += 1; return int(fin[k["i"]])
nw.call = call2; r = nw.build_btc(tag="r153ai"); os.remove(f"{W}/ev_r153ai.parquet"); r["ai"] = ai; r["veto"] = veto & ~np.isnan(ai); r["big"] = A.big.reindex(range(n)).values; r["kw"] = T.side.values; r["alert0"] = A.alert.reindex(range(n)).fillna(False).values; assert (r.i.values == T.i.values).all(); r.to_parquet(f"{RAW}/r153_news/ev_ai.parquet"); print(len(r), "read", int((~np.isnan(ai)).sum()), "veto", int(r.veto.sum()), "AI differs from keyword call", float((ai != T.side.values)[~np.isnan(ai)].mean()))
