"""Random draw of 20 figures: 8 from final/REPORT.md, 12 from the summary sections of the ten team reports (seed 20251225)."""
import re,random
B='/home/user/mint/research/round4/'; rng=random.Random(20251225)
def toks(s,f):
    out=[]
    for ln,l in enumerate(s.split('\n'),1):
        if l.startswith(('#','Simulated','Paper')) or not l.strip(): continue
        for m in re.finditer(r'(?<![\w.])[-+]?\$?\d*\.?\d+%?',l):
            if re.fullmatch(r'20[12]\d|\d\.',m.group()) or m.start()<3: continue
            c=l[:m.start()].split('|'); out.append((f,ln,m.group(),l[max(0,m.start()-110):m.end()+50],c[1][:50] if len(c)>1 else '',len(c)-1))
    return out
def summ(t):
    s=open(B+t+'/REPORT.md').read(); p=s.split('\n## '); return s.split('\n## ')[0] and '\n'.join(('## '+x) for x in p[1:2])
F=toks(open(B+'final/REPORT.md').read(),'final'); T=[]
for t in 'v2 plan partials fulltrend info learn income_trad income_crypto review_a review_b'.split(): T.append(toks(summ(t),t))
d=rng.sample(F,8)
for t in T: d.append(rng.choice(t))
d+=[rng.choice(T[i]) for i in rng.sample(range(10),2)]
for i,x in enumerate(d,1): print(i,x[0],'line',x[1],'FIGURE',x[2],'| row',x[4],'col',x[5],'\n   ...',x[3])
