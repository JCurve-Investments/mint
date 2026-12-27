"""own replay test: both assets, own seeds, original learner fed row by row as live.py does"""
import sys,json,subprocess,datetime as dt; sys.dont_write_bytecode=True
A='/tmp/rv2/9qlxga/research/intelligence'; sys.path.insert(0,A)
import numpy as np, learner as L, stream, walk as W
rng=np.random.default_rng(808); past=stream.past(A+'/data/btc_past.json',A+'/data/gold_past.json'); rows=[]; own={}
for a,ppy,wm in (('btc',365,.6),('gold',252,.5)):
    pc=None; R=[]
    for i in range(1100):
        c={k:bool(rng.random()<.5) if i%9==0 or pc is None else pc[k] for k in L.CONDS}|dict(always=True); w=wm*(i%25>4); bad=c['weak'] and i<700
        R.append(dict(asset=a,date=str(dt.date(2027,1,1)+dt.timedelta(i)),gain=float(w*(rng.standard_t(3)*.012+(-.02 if bad else .012))),weight=w,finance=8e-5,unit_cost=.0015,cond=c,prev_cond=pc or c,size=dict(adaptive=1.))); pc=c
    _,_,S=W.walk([r for r in past[a] if r['date']<='2025-06-30'],ppy); S['was']=0.; L.new_days_only(S); o=[]
    for i,r in enumerate(R):
        if i>1: L.learn(S,**{k:R[i-2][k] for k in ('date','gain','weight','finance','unit_cost','cond','prev_cond')})
        o.append(L.size(S,r['cond']))
    own[a]=np.array(o); rows+=R
def go(q,n):
    f=f'/tmp/rv2/rows_{n}.jsonl'; open(f,'w').write('\n'.join(map(json.dumps,q))); p=subprocess.run([sys.executable,'-B','/home/user/mint/research/preserve/learn2/replay.py','--rows','live','--inputs',f,'--json',f'/tmp/rv2/o{n}.json'],capture_output=True,text=True); assert p.returncode==0,p.stderr[-500:]; return json.load(open(f'/tmp/rv2/o{n}.json'))
x=go(rows,0); v=[dict(r) for r in rows]; T='2028-06-01'
for r in v:
    if r['date']>=T: r['gain']=float(rng.normal(0,.05)) if r['weight'] else 0.
y=go(v,1)
for a in ('btc','gold'):
    for k in ('running rule, recomputed','P1','P1-D'):
        s,t=x[a][k]['sizes'],y[a][k]['sizes']; d=sorted(s); i=d.index(T); A_=np.array([s[z] for z in d]); B_=np.array([t[z] for z in d]); print(a,k,'same up to 2 rows after the change',np.array_equal(A_[:i+2],B_[:i+2]),'later moved',not np.array_equal(A_,B_),'sizes used',len(set(A_)),('equals original learner '+str(np.allclose(A_,own[a]))) if 'running' in k else '')
