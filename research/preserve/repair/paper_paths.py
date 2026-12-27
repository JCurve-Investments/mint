"""The two ruined exam histories themselves, run through the paper programs, and a third form for FWD-REFINED: wait for the refill, but sell the coins at the exchange that the rules don't want."""
from paper_test import *
import paper_test as PT
f=TMP+'/p2/'+B['refine'][1]; t=open(f).read(); a="nothing is sold again before the money is there\n            return\n"; assert t.count(a)==1
t=t.replace(a,"nothing is sold again before the money is there\n            y = min(max((self.cx + self.ck) * px - .5 * w * self.value(px), 0.), self.cx * px)\n            k = y * (self.p['coin_ex'] + self.p['slip'] + self.p['slip_vol'] * vol)\n            self.cx -= y / px\n            self.dollars += y - k\n            self.cost += k\n            return\n"); os.makedirs(TMP+'/p4',exist_ok=True); open(TMP+'/p4/refined.py','w').write(t); R3=load('refined_sell',TMP+'/p4/refined.py'); watch(R3.Account)
FORMS['FWD-REFINED, waits and sells coins']=lambda D:[r for r in R3.walk(D) if r['book']=='refined']
import test_repair as TR
O=[]
for w,h,v,s in(('wide_range',2033,'6',TR.F1|TR.C2),('crash_and_failure',2047,'2',{})):
    M,x=TR.exam.make(w,h); a=TR.four(M,x,v,s,{})[0]; I=TR.CALL['a'][1]; d0=int(np.argmax(np.diff(a[:,C['closed']])>0))
    for k in range(1,15):                                                     # the account starts 1 to 14 days before the jump: other weekdays, other state
        i=24*(d0-k); n=24*(k+30); D=days_of(100*M.p[i:i+n+1]/M.p[i],100*M.H[i:i+n]/M.p[i],100*M.L[i:i+n]/M.p[i],size=I.wb[i//6:(i+n)//6],gold=0.)
        for f in('FWD-REFINED','FWD-REFINED repaired','FWD-REFINED, waits and sells coins','FWD-COMPARE GROWTH','FWD-COMPARE full trend','one-market refined MINT, Bitcoin','one-market GROWTH, Bitcoin'): z=go(f,D); O.append((w,h,f,k,z['closed'],z['without_cash'],z['end'],z['low']))
O=pd.DataFrame(O,columns='world h form k closed no_cash end low'.split()); print(O.groupby(['world','h','form'],sort=False).agg(starts_with_closing=('closed',lambda s:int((s>0).sum())),most_closings=('closed','max'),most_reopened_without_cash=('no_cash','max'),end_worst=('end','min'),end_mean=('end','mean'),lowest=('low','min')).round(3).to_string())
O=[]
for at in range(24*4,24*21,5):
    for J in(2.55,3.):
        for nm,k in(('flat',{}),('swing 1%',dict(noise=.01)),('falls back after 20 h',dict(back=(20,1.))),('falls back after 5 h',dict(back=(5,1.))),('half back after 20 h',dict(back=(20,1+(J-1)/2))),('doubles after 20 h',dict(back=(20,2*J)))):
            D=days_of(*shock(J,at,seed=at,**k)); O.append((J,nm,*[go(f,D)['end'] for f in('FWD-REFINED','FWD-REFINED repaired','FWD-REFINED, waits and sells coins','FWD-COMPARE GROWTH')]))
O=pd.DataFrame(O,columns='J after as_is waits waits_and_sells growth_waits'.split()); print(O.groupby(['J','after'],sort=False).agg(['mean','min']).round(3).to_string())
