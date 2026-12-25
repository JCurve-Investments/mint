"""After the look: stop filter directly against the simple stops (description)."""
from rules import *
O={}
for w in('dev','conf'):
    L=load(w);fam={x['name']:x['fam'] for x in L};b=lambda W:book(panel(L,W),fam);f=b([band(x,post(x)[0]) for x in L])
    for k,W in {'fall of 3 swings, back':[fall(x,3) for x in L],'CUSUM 3, back':[cusum(x,3) for x in L],'last 3 years':[ndays(x,3) for x in L],'BAYES 95':[bayes(x) for x in L],'BAYES 50':[bayes(x,.5) for x in L]}.items(): O[f'{w}: stop filter less {k}']=boot(f-b(W));print(w,k,O[f'{w}: stop filter less {k}'])
json.dump(O,open('out/last.json','w'),indent=1)
