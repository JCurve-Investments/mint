"""CORE's gain: a reason of its own or path luck? order hour moved (24), band moved, entry orders on/off"""
from own import *
M,I,X0=real(); END=RD<=pd.Timestamp('2025-06-26'); c=M.ir; O={'2015':(RD>='2015-10-01')&END,'2020':(RD>='2020-01-01')&END}; out=[]
def adv(x,y,on): u=(x-c)[on].std()/(y-c)[on].std(); r=c+u*(y-c); return cagr(x[on])-cagr(r[on]),fall(x[on])-fall(r[on]),cagr(x[on])-cagr(y[on]),fall(x[on])-fall(y[on])
for ev in(False,True):
    for band in(.10,.15,.2,.25):
        for sh in(range(-12,12) if band==.2 else (0,)):
            y=core(M,I,'base',shift=sh,ev=ev,band=band)[0]
            for n in('F1','A2','A3','A4'):
                x=core(M,I,n,shift=sh,ev=ev,band=band)[0]
                for s,on in O.items(): out.append((ev,band,sh,n,s)+tuple(float(q) for q in adv(x,y,on)))
D=pd.DataFrame(out,columns='ev band shift name start adv dfallrival dret dfall'.split()); pd.set_option('display.width',200)
q=D[D.band==.2]; print(q.groupby(['ev','name','start'])[['adv','dfallrival','dret','dfall']].agg(['mean','min','max']).round(2).to_string())
h=q[(q.ev==False)]; a=h[h['shift']==0].set_index(['name','start']).adv; print('share of 24 order hours with gain at least as large as the real one'); print({k:round((h[(h.name==k[0])&(h.start==k[1])].adv>=a[k]).mean(),2) if False else round((h[(h['name']==k[0])&(h['start']==k[1])].adv>=a[k]-1e-9).mean(),2) for k in a.index})
print('order hour as run, by width of the no-trade band'); print(D[D['shift']==0].pivot_table(index=['ev','name','start'],columns='band',values='adv').round(2).to_string())
