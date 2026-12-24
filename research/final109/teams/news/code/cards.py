import pandas as pd,numpy as np,re
from build import N
x=pd.read_parquet("/tmp/e8/raw/f109_news/coinheads.parquet");x=x.drop_duplicates("title");x=x[x.t>="2020-01-01"]
w=1/x.groupby("s").s.transform("size")**.5; q=x.sample(850,weights=w,random_state=109).reset_index(drop=True)
def mask(s,t): t=re.sub(N[s],"COIN",t);t=re.sub(r"20[12]\d","YEAR",t);return t[:105]
q["m"]=[mask(s,t) for s,t in zip(q.s,q.title)];q.to_parquet("/tmp/e8/raw/f109_news/cards.parquet")
for i,m in enumerate(q.m): print(i,m)
