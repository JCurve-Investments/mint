"""Signals and holdings of today's two books (old code, imported from the scratch copy). Writes OUTN/pos.pkl (by midnight; gold by session date in gold_on)."""
import sys; sys.path.insert(0, "/home/user/wt/e8/research/confidence")
from base4 import *
p = px6(); b, S = btc_books(p); H = pd.DataFrame(S).ffill(limit=3); g = gold_px(); _, G = gold_book(g, np.ones(len(g))); ix = pd.date_range("2015-08-01", "2025-06-30"); q = p[p.index.hour == 0]
o = pd.DataFrame(dict(btc=H[H.index.hour == 0].mean(axis=1).reindex(ix), gold=G.shift(2).reindex(ix).ffill(), ret=b.reindex(ix), on=pd.Series(on_signal(q), q.index).reindex(ix), gold_on=pd.Series(gold_on(g).astype(float), g.index).reindex(ix), book0=btc_books(p)[1][0].reindex(ix)), ix); os.makedirs(f"{RAW}/news_vol", exist_ok=True); o.to_pickle(f"{RAW}/news_vol/pos.pkl"); print(o.describe())
