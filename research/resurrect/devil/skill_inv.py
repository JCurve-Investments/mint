"""Rule check of every audit row: recomputes the 90% range and power from the stored text and compares with the verdict."""
import json,re,collections
from scipy.stats import norm
A='/home/user/wt/res/research/resurrect/audit/'
R=[json.loads(l)|{'f':f[10:16],'n':i} for f in('inventory_before.jsonl','inventory_23dec.jsonl') for i,l in enumerate(open(A+f))]
num=r'([-+]?\d*\.?\d+)'
def P(r):
    t=r['power_note'] or ''; m=re.search(r'90% range '+num+' to '+num,t); u=re.search(r'useful '+num,t); c=re.search(r'(\d+)% chance of finding|finding a useful [-+\d.]+: (\d+)%',t); 
    return (float(m[1]),float(m[2])) if m else None, float(u[1].rstrip('.')) if u else None, int(c[1] or c[2]) if c else None
O=collections.Counter(); L=collections.defaultdict(list)
for r in R:
    rg,u,c=P(r); r['rg'],r['u'],r['c']=rg,u,c; g=r['verdict']=='genuinely rejected'
    if g:
        k='no range' if rg is None or u is None else 'upper>=useful' if rg[1]>=u else 'upper<useful, power<50' if (c or 0)<50 else 'ok'
        L[k].append(r)
    elif r['verdict']=='inconclusive' and rg and u and rg[1]<u and (c or 0)>=50: L['inconclusive but rejectable'].append(r)
    if rg and u and isinstance(r['se'],str)==False and r['se'] is None: pass
for k,v in L.items():
    print('##',k,len(v)); 
    if k!='ok':
        for r in v: print('  ',r['f'],r['n'],r['id'],'|',r['result'][:140],'| se',r['se'],'|',r['power_note'][:230],'| p',r['p'])
print('ok thresholds:'); 
for r in L['ok']: print('  ',r['f'],r['n'],r['id'],r['rg'],r['u'],r['c'],'|',r['se'],'|',r['result'][:90])
inc=[r for r in R if r['verdict']=='inconclusive' and r['rg'] and r['u'] and r['rg'][1]<r['u'] and (r['c'] or 0)<50]; print('inconclusive with the same pattern as the 34 (upper<useful, power<50):',len(inc),[r['id'] for r in inc])
k=lambda r: .013 if re.search('loss units|QLIKE|forecast-loss',r['power_note']) else 1. if 'over base rate' in r['power_note'] else r['u']
bad=[(r['id'],r['rg'][1],r['u'],k(r)) for r in L['ok']+L['upper<useful, power<50'] if r['rg'][1]>=k(r)]; print('rejected rows whose upper end is not below the yardstick used elsewhere (.013 QLIKE, 1 point of hit rate):',len(bad),bad); print('left with range and power',len([r for r in L['ok'] if r['rg'][1]<k(r)]))
