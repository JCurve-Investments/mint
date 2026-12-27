"""own test 3: paper classes, straight from the archived branches"""
import sys,math,importlib.util; sys.dont_write_bytecode=True
from datetime import date,timedelta
import numpy as np
A='/tmp/rv2/vwnqja/research/compare/'; sys.path[:0]=[A+'early']
import early as Y; C=Y.C; F=C.F
s=importlib.util.spec_from_file_location('ref','/tmp/rv2/xkvkx8/research/refine/forward/refined.py'); R=importlib.util.module_from_spec(s); s.loader.exec_module(R)
ONE=timedelta(1)
def days(p,size=0.,start=None):
    n=(len(p)-1)//24; start=start or R.START; o=[]
    for i in range(n):
        d=start+i*ONE; q=p[24*i:24*i+25]; r=dict(day=str(d),price=list(q),contract=list(q),high=[max(a,b) for a,b in zip(q,q[1:])],low=[min(a,b) for a,b in zip(q,q[1:])],size=[size]*4,vol=[.04]*4,gap=[None]*4,funding=.03,bill=.03/365,best_mint=0.,gold=[[str(d),100.,0.]] if R.nyse(d) else [],funds=[],notes=[],fund_notes=[],crash=0.,)
        if i==0: r|=dict(gold_before=[str(d-ONE),100.,0.],funds_before=[str(d-ONE),1.,0.])
        o.append(r)
    return o
EV=[]
def hook(cls):
    b,h,d=cls.bitcoin,cls.hour,cls.deliver
    def bitcoin(s,px,*a,**k):
        w=s.bare; b(s,px,*a,**k)
        if w and not s.bare: EV.append((id(s),'o',s.dollars/s.value(px)))
    def hour(s,*a):
        c=s.closed; h(s,*a)
        if s.closed>c: EV.append((id(s),'X',0))
    def deliver(s,hr,px):
        m=s.moves; d(s,hr,px)
        if s.moves>m: EV.append((id(s),'$',0))
    cls.bitcoin,cls.hour,cls.deliver=bitcoin,hour,deliver
hook(R.Account); hook(F.Account)
def early(name,D): return [r for r,_ in Y.trend_rows(Y.Period('official'),name,'bitcoin',D)]
W={'FWD-REFINED':lambda D:[r for r in R.walk(D) if r['book']=='refined'],'MINT one-market':lambda D:early(Y.MINT,D),'GROWTH':lambda D:[r for r,_ in C.trend_walk(C.GROWTH,D)],'FULL':lambda D:[r for r,_ in C.trend_walk(C.FULL,D)],'GROWTH one-market':lambda D:early(C.GROWTH,D)}
def go(k,D):
    EV.clear(); w=W[k](D); i=EV[0][0] if EV else 0; q=[e for e in EV if e[0]==i]; t=''.join(e[1] for e in q); n=0; money=True
    for c in t:
        if c=='X': money=False
        elif c=='$': money=True
        elif not money: n+=1
    e=[float(r['equity'])/1e4 for r in w]; return dict(end=e[-1],low=min(e),cl=sum(int(r['closed_by_exchange']) for r in w),nocash=n,seq=t[:60])
def jump(at,J,n=30,back=None): p=np.full(24*n+1,100.); p[at+1:]=100*J; 
def path(at,J,n=30,back=None,b=1.):
    p=np.full(24*n+1,100.); p[at+1:]=100*J
    if back: p[at+1+back:]=100*b
    return p.tolist()
if __name__=='__main__':
    for k in W:
        lo,hi=1.3,4.
        for _ in range(16): m=(lo+hi)/2; lo,hi=(lo,m) if go(k,days(path(200,m,14)))['cl'] else (m,hi)
        print(k,'closes from',round(hi,4),{J:go(k,days(path(13*24+16,J))) for J in (2.6,)})
    # every hour of 40 days: most reopenings without money
    for k in ('FWD-REFINED','MINT one-market','GROWTH'):
        z=[(go(k,days(path(h,2.55,30))),h) for h in range(72,24*21)]; m=max(z,key=lambda x:x[0]['nocash']); print(k,'most reopened without cash',m[0]['nocash'],'at hour',m[1],R.START+timedelta(hours=0,days=m[1]//24),m[1]%24,'h; most closings',max(x[0]['cl'] for x in z),'worst end',min(x[0]['end'] for x in z))
    for J in (2.55,3.,4.):
        for bk in (None,5,20):
            r={k:[go(k,days(path(h,J,24,bk))) for h in range(75,24*14,11)] for k in ('FWD-REFINED','GROWTH','MINT one-market','GROWTH one-market')}
            print(J,'back after',bk,{k:(round(np.mean([x['end'] for x in v]),2),round(min(x['low'] for x in v),2),max(x['cl'] for x in v)) for k,v in r.items()})
