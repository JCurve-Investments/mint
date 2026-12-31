import sys; sys.dont_write_bytecode=True
from small import *
STEP=.001*PB; ref=go()[0]
for a in(1000,2000,3000,4000,5000):
    for nm,m,lo in(('10',10,0),('100',100,0),('.001',STEP,STEP)):
        x,C=go(mn=m/a,lot=lo/a,near=1,gmn=1/a); l=line(x,ref,C); print(a,nm,[round(float(l[c]),2) for c in('d15','d20','fall15','fall20','swing15','swing20','n15')])
