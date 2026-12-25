"""Blind answers joined to event rows. +1 up, -1 down; big = marked important. Letters only; no headline is stored in the repository."""
import json, numpy as np, pandas as pd, re
import cards, cards2, cards3
def parse(f):
    o={}
    for l in open(f):
        a=l.split(); s=int(a[0])
        for j,c in enumerate(a[1:]): assert c in "udUD" and s+j not in o,(l,c); o[s+j]=c
    assert sorted(o)==list(range(len(o))),f; return o
a=parse('/tmp/e8/raw/r153_news/reading.txt'); b_=parse('/tmp/e8/raw/r153_news/reading2.txt'); print(len(a),len(b_),len(cards2.ok))
ix=cards.ix; rows=[(int(ix[k]),c,1) for k,c in a.items()]+[(int(ix[cards2.ok[q]]),c,2) for q,c in b_.items()]+[(int(ix[cards3.ok[q]]),c,3) for q,c in parse('/tmp/e8/raw/r153_news/reading3.txt').items()]
d=pd.DataFrame(rows,columns=['row','c','part']); d['ai']=np.where(d.c.str.lower()=='u',1,-1); d['big']=d.c.str.isupper(); d['alert']=cards.al[d.row.values]; assert d.row.is_unique
d.to_csv('/home/user/mint/research/resolve153/teams/news/code/blind_answers.csv',index=False); print(d.ai.mean(),d.big.mean(),d.alert.sum(),len(d))
