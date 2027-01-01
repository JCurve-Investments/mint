# was the harm in oil from big days? and cost needed for design 1 indexes, repaired; last 10 minutes only
import fixed,pickle; from lib import *
B=pickle.load(open('/tmp/inc_open.pkl','rb'))
for g in('index','oil','metal','currency'):
    o=[]
    for lo,hi in((0,.5),(.5,1),(1,2),(2,99)): P={m:T[((T.sig/T.ss).abs()>=lo)&((T.sig/T.ss).abs()<hi)] for m,T in B.items()}; o.append('%.1f to %g: %+.2f (%.2f)'%(lo,hi,*bp(P,'F1',[g])[:2]))
    print(g,'by size of move, 2017+',o)
