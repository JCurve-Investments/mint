"""Third part: the random non-alert cards dropped by amendment 1."""
from cards import *
ok=[k for k in range(1070,len(ix)) if not al[ix[k]]]
if __name__=="__main__":
    s,e=int(sys.argv[1]),int(sys.argv[2])
    for q in range(s,min(e,len(ok))): print(q, m(r.title.iloc[ix[ok[q]]])[:90])
