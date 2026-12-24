"""Second part: only the alert cards left in the shuffled order (chosen for coverage of the alert trades, before any outcome)."""
from cards import *
ok=[k for k in range(1070,len(ix)) if al[ix[k]]]
if __name__=="__main__":
    s,e=int(sys.argv[1]),int(sys.argv[2])
    if s==0: print("left",len(ok))
    for q in range(s,min(e,len(ok))): print(q, m(r.title.iloc[ix[ok[q]]]))
