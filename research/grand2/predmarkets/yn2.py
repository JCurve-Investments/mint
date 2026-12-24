import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from sim import *
t=cached('design');A=ruleM(t);T=ruleT(t);R=[]
z=pick(T,50,0,1e9)
for y in(True,False):
    for a,b in((50,65),(65,80),(80,90),(90,100)):
        for w,(lo,hi) in WIN.items():
            v=z[(z.yes==y)&(z.c>=a)&(z.c<b)&(z.hrs>lo)&(z.hrs<=hi)];R.append(dict(rule='T buys '+('YES' if y else 'NO'),band=(a,b),win=w,**stat(v.g-tfee(v.c2),v.stake,v.day,v.event)))
    for b0,b in((0,5),(5,20),(20,50)):
        for w,(lo,hi) in WIN.items():
            v=A[(A.yes==y)&(A.q>b0)&(A.q<=b)&(A.hrs>lo)&(A.hrs<=hi)]
            for nm,u in(('strict',v[v.strict>0]),('touch',v)): R.append(dict(rule='M sells '+('YES ' if y else 'NO ')+nm,band=(b0,b),win=w,**stat(u.g,u.stake,u.day,u.event)))
print(pd.DataFrame(R).round(2).to_string(index=False))
