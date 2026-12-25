"""Where does BAYES's lead come from? Switch against selection; per-expert simple rules; equal swing without future."""
from attack import *
import json
O={}
def roll(x,L,tcrit=1.645):
    T=len(x);c=np.vstack([np.zeros((1,x.shape[1])),np.cumsum(x,0)]);c2=np.vstack([np.zeros((1,x.shape[1])),np.cumsum(x*x,0)]);W=np.zeros_like(x)
    m=(c[L:T]-c[:T-L])/L;s=np.sqrt((c2[L:T]-c2[:T-L])/L-m*m);W[L:]=np.where(m/s*np.sqrt(L)>tcrit,m,0);return norm1(W)
S1=(W.sum(1)>0).astype(float)
Q={'FROZEN':np.tile(wF,(N,1)),'BAYES':W,'FROZEN weights with BAYES on/off switch':wF[None]*S1[:,None],'BAYES weights without the 95% mark (positive mean only)':tbayes(x,D,.5),
 **{f'each expert: last {L} days, t above 1.645':roll(x,L) for L in (60,90,180,365)}, **{f'each expert: last {L} days above 0':roll(x,L,0.) for L in (90,180)}}
per=[('2021-07-01','2022-12-31'),('2023-01-01','2023-12-31'),('2024-01-01','2025-06-30'),('2023-01-01','2025-06-30')]
for k,w in Q.items():
    r=(w*x).sum(1);h=riskscale(w,x)*r;o={}
    for a,e in per:
        i=(d>=a)&(d<=e);o[a[:4]+'-'+e[:4]]=dict(team_scale=stat(r[i]*U),swing_target=stat(h[i]))
    i=d>='2023-01-01';o['in market']=round(float((w.sum(1)>0)[i].mean()),2);o['BAYES less this since 2023, swing target']=stat((riskscale(W,x)*b-h)[i]);O[k]=o;print(k,json.dumps(o),flush=True)
json.dump(O,open('out/attack_switch.json','w'),indent=1)
