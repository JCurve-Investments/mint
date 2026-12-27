"""own test 4: the trigger level by running the class from states at the edge of the range, and after legal histories"""
from p1 import *
def trig(cx,D,short,E=1.,cls=R.Account):
    a=cls(1.); 
    def closes(x):
        a=R.Account(1.-cx-D-.135); a.dollars=D; a.cx=cx; a.ck=.135; a.q=-short; a.hour(1.,1.,1.,1.,x,1.,0.,0.); return a.closed>0
    lo,hi=1.,6.
    for _ in range(40): m=(lo+hi)/2; lo,hi=(lo,m) if closes(m) else (m,hi)
    return hi
print('fresh .24/0/.375',trig(.24,0,.375),'edge .20/-.05/.375',trig(.20,-.05,.375),'edge coins high, short .4125',trig(.20,-.05,.4125),'+ net zone',trig(.20,-.05,.4325))
# legal histories: ramp by r over h hours, then a jump: least jump that closes, seen from the price just before it, and from the start
best={}
for name in ('FWD-REFINED',):
    for ramp in (1.,1.1,1.2,1.3,1.4,1.5):
        for hrs in (6,24,72):
            for at in range(24*13,24*13+24*6,7):      # around the long weekend 15-19 January
                def P(J,n=26): p=np.full(24*n+1,100.); i=np.arange(24*n+1); p=100*ramp**np.clip((i-at)/hrs,0,1); p[at+hrs+2:]*=J; return p.tolist()
                lo,hi=1.01,4.
                if not go(name,days(P(hi)))['cl']: continue
                for _ in range(9): m=(lo+hi)/2; lo,hi=(lo,m) if go(name,days(P(m)))['cl'] else (m,hi)
                k=(ramp,hrs); best[k]=min(best.get(k,(9,0)),(round(hi,3),at))
print('least last jump after a ramp:',best)
