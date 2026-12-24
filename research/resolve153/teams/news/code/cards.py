"""Blind cards: shuffled titles, years and prices masked. Prints only number and title."""
import pandas as pd, numpy as np, re, sys, json
r=pd.read_parquet('/tmp/e8/raw/r153_news/ev_titles.parquet',columns=['f','old','prob','side','title']); al=((r.f!="B4")&~r.old&(r.prob>=.55)&(r.side!=0)).values
g=np.random.default_rng(153); a=np.where(al)[0]; o=g.choice(np.where(~al)[0],1000,replace=False); ix=g.permutation(np.r_[a,o]); json.dump([int(i) for i in ix],open('/tmp/e8/raw/r153_news/cards.json','w'))
def m(t):
    t=re.sub(r'\b20[012]\d\b','YYYY',t); t=re.sub(r'\$\s?\d{1,3}(,\d{3})+(\.\d+)?|\$\s?\d+(\.\d+)?\s?[kK]\b|\b\d+(\.\d+)?[kK]\b','$P',t); t=re.sub(r'\b(January|February|March|April|June|July|August|September|October|November|December)\b','MONTH',t); return re.sub(r'\s+',' ',t)[:100]
if __name__=="__main__":
    s,e=int(sys.argv[1]),int(sys.argv[2])
    for k in range(s,min(e,len(ix))): print(k%1000 if False else k, m(r.title.iloc[ix[k]]))
