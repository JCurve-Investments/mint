import re,glob,numpy as np
R='/home/user/mint/research/refine/'; L=[]
for t in('cost','decide','falls','alloc','intel','adapt','safe','final'):
    for i,l in enumerate(open(R+t+'/REPORT.md'),1):
        if l.startswith('#') or 'Code:' in l: continue
        f=[m for m in re.finditer(r'(?<![\w.])[+-]?\d*\.\d+(?![\w])',re.sub(r'`[^`]*`|\]\([^)]*\)',lambda m:' '*len(m[0]),l))]
        if f: L.append((t,i,l,f))
g=np.random.default_rng(20261225); print(len(L),'lines')
for j in sorted(g.choice(len(L),20,False)):
    t,i,l,f=L[j]; m=f[g.integers(len(f))]; print(f'{t}:{i} [{m[0]}] ...{l[max(0,m.start()-130):m.end()+60].strip()}\n     HEAD {l[:90]}')
