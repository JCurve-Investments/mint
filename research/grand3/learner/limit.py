"""The hard limit. (a) CUSUM theory (optimal: Moustakides 1986): mean time between false alarms against mean delay when an income of known Sharpe S drops to E.
Continuous time, information rate I=(S-E)^2/2 a year: false = (e^b-b-1)/I, delay = (e^-b+b-1)/I. (b) best possible money with known death rate: hold while the exact filter's mean is above zero."""
from rules import *
from scipy.optimize import brentq
O={}
for S,E in ((.5,0),(1,0),(1.5,0),(2,0),(3,0),(.5,-.5),(1,-.5),(2,-.5)):
    I=(S-E)**2/2;r={}
    for FA in (5,10,20,50,100): b=brentq(lambda b:(np.exp(b)-b-1)/I-FA,1e-6,40);r[FA]=round(12*(np.exp(-b)+b-1)/I,0)
    O[f'{S} to {E}']=r;print('Sharpe',S,'->',E,'months of delay for one false alarm in N years',r,flush=True)
@njit(cache=True)
def sim(S,E,lam,A,Y,n,seed,rev):
    np.random.seed(seed);tot=0.;orc=0.;hol=0.;liv=0.;keep=0.;los=0.;dead=0.;ld=1-np.exp(-lam/A);lr=1-np.exp(-rev/A)
    for i in range(n):
        al=True;p=1.
        for t in range(int(A*Y)):
            if al and np.random.random()<ld: al=False
            elif not al and np.random.random()<lr: al=True
            m=(S if al else E)/np.sqrt(A);w=1. if p*S+(1-p)*E>0 else 0.;w=w if E<0 else (1. if p>.5 else 0.)
            z=m+np.random.randn();tot+=w*m;hol+=m;orc+=max(m,0.)
            if al: liv+=m;keep+=w*m
            else: los+=w*m;dead+=m
            p=p*(1-ld)+(1-p)*lr;a=p*np.exp(-.5*(z-S/np.sqrt(A))**2);b=(1-p)*np.exp(-.5*(z-E/np.sqrt(A))**2);p=a/(a+b)
    k=10*np.sqrt(A)/(A*Y*n);return tot*k,hol*k,orc*k,keep/liv,(los/dead if dead!=0 else 0.)
B={}
for S in (.5,1,1.5,2):
    for E in (-.25,-.5,-1):
        for lam in (.05,.1,.2): t,h,o,k,l=sim(S,E,lam,252,15,1500,1,.0);B[f'S {S} dead {E} rate {lam}']=dict(best=round(t,2),hold=round(h,2),knows_all=round(o,2),share_of_possible_gain=round((t-h)/(o-h),2),living_kept=round(k,2),dead_loss_still_paid=round(l,2));print(S,E,lam,B[f'S {S} dead {E} rate {lam}'],flush=True)
json.dump(dict(delay_months=O,best_money=B),open('out/limit.json','w'),indent=1)
