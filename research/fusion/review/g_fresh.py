import numpy as np,pandas as pd
from a_exam import adv,say,ip
from scipy import stats
D=pd.read_pickle('/tmp/fu_review_fresh.pkl'); print(D.h.nunique(),'new histories a world'); cs=['c100','c010','c001','c110','c101','c011','c111']; lab={'c100':'five lengths','c010':'one protection','c001':'rest','c110':'lengths+one','c101':'lengths+rest','c011':'one+rest','c111':'D2'}
for b in('X1','X0'):
    for l,r,m in(('median fall','fall','median'),('mean fall','fall','mean'),('90th pct','fall','p90'),('inside-day median','infall','median'),('swing','sw','mean'),('paired fall','fall','pair'),('paired swing','sw','pair')): print(b,f'{l:18s}',say(adv(D,'c111',b,r,m)))
for l,r,m in(('median fall','fall','median'),('swing','sw','mean'),('paired swing','sw','pair')):
    print('--',l); V={c:adv(D,c,'X1',r,m) for c in cs}; S={c:v[v.index.str[0]!='o'] for c,v in V.items()}
    for c in cs: print('  ',lab[c],say(V[c]))
    v={k:S[k].mean() for k in cs}|{'c000':0.}; g=lambda *b:v['c'+''.join(map(str,b))]
    import itertools,math
    for i in range(3):
        t=0.
        for b in itertools.product((0,1),repeat=3):
            if b[i]: continue
            q=list(b); q[i]=1; s=sum(b); t+=math.factorial(s)*math.factorial(2-s)/6*(g(*q)-g(*b))
        print('   share of',('five lengths','one protection','rest')[i],round(t,2))
a=adv(D,'c111','X1','fall','median'); s=a[a.index.str[0]!='o']; print(a.sort_values().round(2).to_dict()); t=s.mean()/(s.std(ddof=1)/26**.5); print('t',round(t,2),'one-sided p',stats.t.sf(t,25),'wilcoxon',stats.wilcoxon(s).pvalue)
for m in range(3): print('mechanism','RLB'[m],say(adv(D[D.h%3==m],'c111','X1','fall','median')),'| swing',say(adv(D[D.h%3==m],'c111','X1','sw','mean')))
