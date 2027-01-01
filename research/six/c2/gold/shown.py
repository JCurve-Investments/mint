"""development only: checks and pictures of the cause; nothing here can pass"""
from lib import *; from lib import _s3
w=world('xauusd'); v=world('xagusd')
E=ev(w); 
for k in ('jobs','cpi','fed'):
    e=E[E.k==k]; a=np.array([np.nanmedian(w.rg[e.i,e.m+j]) for j in(-5,0,1,2,5,10,30)]); print(k,len(e),'minute range bp at -5,0,1,2,5,10,30:',a.round(1)); i=e.i.values*N+e.m.values; print('   abs first 5 min',np.abs(lg(w.p[i-1],w.p[i+5])).mean().round(1),'abs next 85',np.abs(lg(w.p[i+6],w.p[i+90])).mean().round(1))
    for nm,x in(('gold',w),('silver',v)):
        for h in(15,30,90): led(f'N1 {k} {h}','dev',nm,*N1(x,(k,),h),x.cost,'shown')
        led(f'N2 {k}','dev',nm,*N2(x,(k,)),x.cost,'shown')
# planted effect: does the engine of each form see 20 bp?
for k in('S1','S3','J1'): r,t=FORMS[k](w); y=r+20; print('planted',k,round(y.mean()/err(y,t),1))
for h in(5,15,30,120,240): led(f'J1 hold{h}','dev','xauusd',*J1(w,hold=h),2,'shown'); led(f'J2 hold{h}','dev','xauusd',*J2(w,hold=h),2,'shown')
for m in(4.,9.): led(f'J1 mult{m}','dev','xauusd',*J1(w,mult=m),2,'shown')
for p in(True,False): led(f'S3 {"held" if p else "failed"}','dev','xauusd',*S3(w,p),2,'shown')
led('S3 5 days','dev','xauusd',*S3(w,None,5),2,'shown'); led('D1 jagged','dev','xauusd',*D1(w,False),2,'shown'); led('L1 rest','dev','xauusd',*L1(w,False),2,'shown')
for k in('S1','S3'): r,t=FORMS[k](w); print(k,pd.Series(r).groupby(pd.DatetimeIndex(t).year).mean().round(1).to_dict())
# how big a move is against the cost, and how much of it a perfect link of .03 would catch
for h in(5,60,240,1380): x=w.p[::h]; r=lg(x[:-1],x[1:]); print('hold',h,'min: average move',np.abs(r).mean().round(1),'bp; link of neighbours',np.corrcoef(r[1:],r[:-1])[0,1].round(3),'needed link for 2 bp',(2/np.abs(r).mean()).round(3), 'needed for 4',(4/np.abs(r).mean()).round(3))
# execution hour for the engine
d=daily(w); st=(d.x.rolling(50).mean()>d.x.rolling(200).mean()).astype(int); c=st.diff(); c=c[200:]; j=np.where(c!=0)[0]+200; print('crossings',len(j),'in',round((w.n-200)/252,1),'years')
for h in(18,20,3,8,10,12): 
    nx=lg(d.x.values[j[j+1<w.n]],w.P[j[j+1<w.n]+1,M(h)])*np.sign(c.values[j[j+1<w.n]-200]); print('wait to',h,'cost of waiting bp',nx.mean().round(1),'err',(nx.std()/len(nx)**.5).round(1))
