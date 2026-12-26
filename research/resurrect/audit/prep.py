"""Holdings of the four Bitcoin books and of the GLD book, saved for the audit."""
import sys; sys.path.insert(0, '/home/user/wt/e8/research/confidence')
from base4 import *
p=px6(); b,S=btc_books(p); H=pd.DataFrame({h:s.reindex(p.index).ffill() for h,s in S.items()}).fillna(0)
B=pd.read_parquet(f"{T3}/best.parquet").fillna(0); print(np.corrcoef(b.reindex(B.index).fillna(0),B.btc)[0,1],b[B.index[0]:].mean()*365,B.btc.mean()*365)
O=pd.DataFrame({f"on{h}":pd.Series(on_signal(p[p.index.hour==h]).astype(float),p.index[p.index.hour==h]).reindex(p.index).ffill() for h in HOURS}).astype(float).fillna(0)
X=H.add_prefix("h").join(O); X["p"]=p; X.to_parquet("/tmp/work/audit/btc6.parquet")
g=gold_px(); r,h=gold_book(g,np.ones(len(g))); pd.DataFrame(dict(p=g,r=r,h=h)).to_parquet("/tmp/work/audit/gld.parquet"); print(X.tail(),len(g),r.mean()*252,r.std()*252**.5)
