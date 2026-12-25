"""Share headlines from two public data sets through the public viewer (one page at a time). A = dated and machine-labelled headlines, shuffled; B = the same publisher sorted by share, every 40th page."""
import hfv, json, os, time, urllib.error, sys
D="/tmp/e8/raw/r153_news/hf"; A="ic-fspml/stock_news_sentiment"; B="khaihernlow/massive-stock-news-analysis-db-for-nlpbacktests"
Q=[]; b=iter(range(20,14070,40))
for i in range(2009):
    Q.append((A,"train",i))
    if i%3==2:
        p=next(b,None)
        if p is not None: Q.append((B,"train",p))
for ds,sp,p in Q:
    f=f"{D}/{'A' if ds==A else 'B'}_{sp}_{p}.json"
    if os.path.exists(f): continue
    for k in range(5):
        try: r=hfv.page(ds,p,sp); json.dump(r,open(f+".p","w")); os.replace(f+".p",f); break
        except urllib.error.HTTPError as e: print(p,e.code,flush=True); time.sleep(60 if e.code==429 else 4)
        except Exception as e: print(p,repr(e)[:80],flush=True); time.sleep(4)
    time.sleep(1.5)
