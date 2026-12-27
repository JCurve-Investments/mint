"""Own markets against the real past: python3 -B realism.py -> out/realism.csv"""
from pg import *
import time
def st(b):
    c=np.r_[0,np.cumsum(b)]; u=np.abs(b); x=np.expm1(b); ac=lambda k:np.corrcoef(u[:-k],u[k:])[0,1]; y=b[200:]; L=c[:-1]; on=np.r_[np.zeros(30,bool),L[30:]>L[:-30]][200:]; ma=roll(np.exp(L),200)[200:]; hi=np.exp(L)[200:]>ma; f=lambda k:365*100*y[k].mean() if k.sum()>10 else np.nan; v30=(c[30:]-c[:-30]).var()/30/b.var()
    legs=[]; h=l=0; up=True
    for i in range(len(c)):
        if up:
            if c[i]>c[h]: h=i
            elif c[i]<c[h]+ln(.8): legs.append(h-l); l=i; up=False
        elif c[i]<c[l]: l=i
        elif c[i]>c[l]+ln(1.25): legs.append(l-h); h=i; up=True
    e=np.where(on,x[200:],0); return dict(swing=100*x.std()*365**.5,tails=((b-b.mean())**4).mean()/b.var()**2-3,worst=100*x.min(),best=100*x.max(),memory_1_20=np.mean([ac(k) for k in range(1,21)]),memory_40_60=np.mean([ac(k) for k in range(40,61,4)]),vr30=v30,legs_a_year=len(legs)/len(b)*365,leg_days=np.median(legs) if legs else np.nan,on_above=f(on&hi),on_under=f(on&~hi),off=f(~on),trend_sharpe=e.mean()/e.std()*365**.5)
A=RD.get_loc(pd.Timestamp('2016-01-01')); R={'real 2016-2025':st(DR[A:])}; z=pd.DataFrame([st(DR[a:a+N3]) for a in range(A,len(DR)-N3,45)]); R['real 3 years, low']=z.min(); R['real 3 years, middle']=z.median(); R['real 3 years, high']=z.max()
t=time.time(); rows={}
for w in WORLDS:
    Q=[]
    for h in range(24):
        M,x=make(w,h); p=M.p[24*S0::24]; assert np.isfinite(M.p).all() and np.isfinite(M.kd).all() and (M.kd>-1).all() and (M.g>0).all() and (M.H>=M.L).all(),w; Q.append(st(np.diff(ln(p)))|dict(m=h%4,end=p[-1]/p[0]))
    Q=pd.DataFrame(Q); rows[w]=Q.median()
    if FAM[w][0]=='Z':
        for m in range(4): R[f'{w} {MECH[m]}']=Q[Q.m==m].median()
print('ms a history',1000*(time.time()-t)/len(WORLDS)/24); T_=pd.concat([pd.DataFrame(R).T,pd.DataFrame(rows).T]).drop(columns='m'); T_.round(2).to_csv('out/realism.csv'); pd.set_option('display.width',240,'display.max_columns',30); print(T_.round(2).to_string())
