import re,numpy as np,pandas as pd;from heads import heads
U=r"(?i)\b(?:surges?|soars?|jumps?|rall(?:y|ies)|skyrockets?|spikes?|climbs?|rises?|rebounds?|breaks? (?:above|past)|tops?|hits)\b";Dn=r"(?i)\b(?:plunges?|crash(?:es)?|drops?|sinks?|tumbles?|plummets?|falls?|slides?|dips?|slips?|below|liquidat\w+)\b"
if __name__=="__main__":
    h=heads();b=pd.read_parquet("/tmp/e8/raw/news/btc1h.parquet");r=np.log(b.c).diff();r=(r/r.rolling(168).std().shift(1)).clip(-8,8)
    q=h[h.title.str.contains(r"(?i)\bbitcoin\b|\bbtc\b")].copy();q["s"]=q.title.str.contains(U).astype(int)-q.title.str.contains(Dn).astype(int);q=q[q.s!=0];q["sd"]=q.s-q.s.mean()
    H=q.t.dt.floor("h")
    def prof(q): 
        H=q.t.dt.floor("h");return [round(float((q.sd.values*np.nan_to_num(r.reindex(H+pd.Timedelta(hours=k)).values)).mean()/q.sd.std()),3) for k in range(-12,5)]
    print("hours",list(range(-12,5)));print("all",len(q),prof(q))
    for y,g in q.groupby(q.t.dt.year): print(y,len(g),prof(g))
    for s in q.source.value_counts().index[:28]: g=q[q.source==s];print(f"{s:16s}{len(g):6d}",prof(g))