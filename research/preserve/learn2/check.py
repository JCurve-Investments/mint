"""tests: switch off = P1's code to the last digit; no look-ahead; without protections L1 and L2 are P1"""
from two import *
lab.ready(); bad=0; la=0; same=0
for b in 'ABC':
    for s in range(20):
        r1,r6,h,*_=world(b,'strong',18600+s); a=soft.run(r1,**P1); z=soft2.run(r1,**P1); bad+=sum(not np.array_equal(x,y) for x,y in zip(a,z)); o=np.ones(len(h)); l=soft2.run(room(r1,o,.75),**P1); same+=not np.array_equal(floor(l[1],o),a[1])
        T=2500+90*s; q1=[x.copy() for x in r1]; q6=[x.copy() for x in r6]; hh=h.copy()
        for q in (q1,q6): q[0][T:]*=-3; q[4][T+2:]=~q[4][T+2:]; q[1][T+1:]=.3
        hh[T+2:]=.25; A,B=rules(r1,r6,h),rules(q1,q6,hh); la+=sum(np.abs(A[k][0][:T+2]-B[k][0][:T+2]).max()>0 for k in A)
print('differences soft/soft2',bad,'| sizes that knew the future',la,'| L1, L2 without protections differ from P1',same)
