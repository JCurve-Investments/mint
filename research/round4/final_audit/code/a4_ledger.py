"""Merge all ledgers; mark registered; Holm over the round. p values as filed by the teams (out/ files), T4 also at review_b's corrected figure."""
import csv,json
from math import erf
B='/home/user/mint/research/round4/'; T='v2 plan partials fulltrend info learn income_trad income_crypto review_a review_b final'.split()
REG={'fulltrend':{f'F0{i}' for i in range(53,60)},'info':{'Q1','Q2','Q3','Q4-S','Q4-C','Q5','Q6'},'learn':{'Q1','Q2','Q3','Q5'},'income_trad':{'T1','T2','T3','T4','T5a','T5b'},'income_crypto':{'T1','T2','T2b','T3','T5','T5b'},'partials':{'1h','1i','2b','2c','2d','2e','2f','4a'},'plan':{f'L{i:02d}' for i in range(1,13)}}
rows=[];cnt={}
for t in T:
    for r in csv.DictReader(open(B+t+'/LEDGER.csv')):
        assert None not in r,(t,r); g=r['id'] in REG.get(t,()); rows.append([t,r['id'],r['question'],'yes' if g else 'no',r['result'],r['error'],r['word']]); c=cnt.setdefault(t,[0,0]); c[0 if g else 1]+=1
csv.writer(open(B+'final_audit/LEDGER_ALL.csv','w')).writerows([['team','id','question','registered yes/no','result','error','verdict']]+rows)
P=lambda z:.5*(1-erf(z/2**.5))
F=[]
for i,p in zip(range(53,60),(.186,.148,.356,.543,.288,.237,.501)): F.append(('fulltrend',f'F0{i}',p))
for k,v in json.load(open(B+'info/out/holm.json')).items(): F.append(('info',k,v[0]))
F+=[('learn','Q1',.9499),('learn','Q2',.4585),('learn','Q3',P(23.1645/3.7369)),('learn','Q5',.7147)]
F+=[('income_trad',k,v) for k,v in json.load(open(B+'income_trad/out/t5.json'))['p'].items()]
F+=[('income_crypto',k,v) for k,v in (('T1',.030),('T2',.60),('T2b',.20),('T3',.14),('T5',.024),('T5b',.46))]
core=list(F)
F+=[('partials','1h floor',.021),('partials','1h sweep',.033),('partials','1h refill',.62),('partials','1h fourth',.08),('partials','1i',.85),('partials','2b',.7836),('partials','2c',.5694),('partials','2d',.9871),('partials','2e',.5887),('partials','2f',.011)]
p4=json.load(open(B+'partials/out/p4.json'))['panel']; F+=[('partials','4a '+k,p4[k+' against M50']['coin+other']['p']) for k in('IR','RS','FB','CO','BE','FR')]
mid=list(F)
F+=[('plan',f'L{i:02d}',p) for i,p in zip(range(1,9),(.14,.26,.26,.25,.19,.20,.74,.22))]+[('plan',a,p) for a,p in (('L09 MINT',.014),('L09 200',.19),('L10 MINT',.010),('L10 200',.23),('L11 MINT',.65),('L11 200',.96),('L12 MINT',.006),('L12 200',.22))]
def holm(f):
    s=sorted(f,key=lambda x:x[2]); m=0; o=[]
    for i,(t,k,p) in enumerate(s): m=max(m,min(1,(len(s)-i)*p)); o.append((t,k,p,m))
    return o
t4=P(.59/.25); out=[]
for nm,f in (('five new-skill teams',core),('plus partials',mid),('plus plan lock-out (called exploratory by its plan)',F)):
    for lab,g in (('as filed',f),('T4 at review_b figure .59 (.25)',[(a,b,t4 if (a,b)==('income_trad','T4') else p) for a,b,p in f])):
        h=holm(g); print(nm,'|',lab,'| n',len(g),[(x[0],x[1],f'{x[2]:.2g}',f'{x[3]:.2g}') for x in h[:6]]); out+=[[nm,lab,len(g),*x[:2],f'{x[2]:.3g}',f'{x[3]:.3g}'] for x in h]
csv.writer(open(B+'final_audit/out/holm_all.csv','w')).writerows([['family','version','tests','team','id','p','holm']]+out)
print(cnt,sum(c[0] for c in cnt.values()),sum(c[1] for c in cnt.values()),len(rows))
