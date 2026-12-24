import re,pandas as pd
def dates(r):
    s=open(f'/tmp/e8/raw/r153_news/rel/rel{r}.txt').read().split('Release Dates:')[-1]; d=pd.to_datetime(re.findall(r'^\d{4}-\d\d-\d\d$',s,re.M)); return d[d<'2025-07-01']
