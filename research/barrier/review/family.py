"""Every ledger row of BARRIER-1, count, and Holm for the rows that carry a number and an error."""
import csv,glob,re
from math import erfc
R=[]
for f in sorted(glob.glob('../*/LEDGER.csv')):
    if 'review/' in f and 'review_t5' not in f: continue
    for r in csv.DictReader(open(f)): R.append((f.split('/')[1],r['id'],r['idea'],r['result'] or '',r['error'] or '',r['verdict'] or ''))
from collections import Counter; print('rows',len(R),Counter(r[0] for r in R))
num=lambda s:[float(x) for x in re.findall(r'(?<![\w.])[+-]?\d*\.?\d+',s.replace('−','-'))]
# result starting figure against first error figure
T=[];N=[]
for g,i,idea,res,e,v in R:
    if re.search('VOID|void|description|choices',v+res) or i in('M1-dev','M2-dev','M3-long','RT5-5','RT5-2d','RT5-2e','BI-T4g','O4'): N.append((g,i)); continue
    a,b=num(res.replace(';',' ')),num(e)
    if not a or not b or b[0]==0: N.append((g,i)); continue
    t=a[0]/b[0]
    if i=='M1-D2': t=1.30/.56
    if i=='M4-dev': t=.34/.11
    if i=='M5-dev': t=.09/.06
    if i=='M5': t=.04/.03
    if i=='M5-D2': t=.06/.06
    if i=='BI-T5s': t=2.5/2.1
    if i=='P1s' : N.append((g,i)); continue
    T.append((erfc(abs(t)/2**.5),t,g,i,idea[:80]))
T.sort(); m=len(T); c=0; print('with a usable number and error',m,'not usable',N)
for k,(p,t,g,i,d) in enumerate(T[:22]): c=max(c,min(1,p*(m-k))); print('%2d t %+.2f p %.5f Holm %.3f  %s %s %s'%(k+1,t,p,c,g,i,d))
