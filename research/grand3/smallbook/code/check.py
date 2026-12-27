"""Plain-loop recount of 40 histories of the account program, written again from PLAN.md; and what later data can change."""
from book import *
d=draw(B=60);A=10000.;w,pot,ev=.2,.1,.2;out=[]
R=run(d,A,w,pot,ev,0.,False);H=run(d,A,w,pot,ev,0.,False,True)
for b in range(40):
    for tk,X in((False,R),(True,H)):
        eq=A;path=[1.];zero=[1.];left=0;k_ok=x_ok=True;tot=0
        for t in range(N):
            if d['new'][b,t] or t==0:
                if tk and eq>A: eq=A
                q0=eq;C=min(ev*eq,5000) if k_ok else 0;P=pot*eq if x_ok else 0;s=d['E'][b]*np.interp(C,[0,250,500,1000,1250,1500,2000,2500,3750,5000],GC)/11756;thin=np.interp(np.log(np.clip(eq,5000,250000)),np.log(SZ),TH)*d['kt'][b]*min(1,eq/5000)*(P>0);crash=(d['kc'][b]+.27)/100*eq*.79*(P>0)
            if not(k_ok and x_ok): p=None;break
            p=w*q0*(d['fund'][b,t]+np.log(1+d['mu'][b]/100)/365.25)+(q0-w*q0-P-C)*d['bills'][b,t]
            p+=crash*d['crash'][b,t]+thin*d['thin'][b,t]
            if d['bad'][b,t]: left=5;bad=min(500,.25*C)*min(1,s/.17)/5
            g=s*d['ev_mean']+s**.5*d['ev'][b,t]+min(500,.25*C)*min(1,s/.17)/730.5
            if left: g-=bad;left-=1
            p+=g;h=np.clip(s*d['held_mean']+s**.5*(d['held'][b,t]-d['held_mean']),0,C)
            if d['fx'][b,t]: p-=P;x_ok=False
            if d['fk'][b,t]: p-=C;k_ok=False
            path.append(path[-1]*(1+p/eq));eq+=p;zero.append(path[-1]*(1-h/eq))
        if p is None: continue            # histories with a failure are compared up to it only in the main program
        a,z=np.array(path),np.array(zero);out.append((b,tk,100*(a[-1]**(365.25/N)-1)-X[b,0],100*(1-a/np.maximum.accumulate(a)).max()-X[b,1],100*(1-z/np.maximum.accumulate(z)).max()-X[b,2]))
print([(int(o[0]),o[1],round(o[2],3)) for o in out if abs(o[2])>.001]);out=np.array(out)[:,2:];print('histories without failure',len(out),'largest difference in return, fall at cost, fall at zero',np.abs(out).max(0))
