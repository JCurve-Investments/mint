"""replay.py on 700 made-up stored rows: sizes of the running rule must equal the original learner's own, step by step; and a later row must not change an earlier size"""
import sys,json,subprocess,os; sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__)); from two import *
import walk as W,datetime as dt
rng=np.random.default_rng(3); new=[]; pc=None
for i in range(700):
    c={k:bool(i%30<12) if k=='stormy' else bool(rng.random()<.4) for k in L.CONDS}|dict(always=True); w=.5*(i%20>3); d=str(dt.date(2026,12,24)+dt.timedelta(i)); new.append(dict(asset='btc',date=d,gain=float(w*(rng.standard_t(4)*.02+(-.035 if c['stormy'] else .025)-(.03 if i>350 else 0))),weight=w,finance=8e-5,unit_cost=.0015,cond=c,prev_cond=pc or c,size=dict(adaptive=1.))); pc=c
A=[r for r in jl0.reals()['btc'] if r['date']<='2025-06-30']; _,_,S=W.walk(A,365); S['was']=0.; L.new_days_only(S); own=[]; k=('date','gain','weight','finance','unit_cost','cond','prev_cond')
for i,r in enumerate(new):
    if i>=2: L.learn(S,**{x:new[i-2][x] for x in k})
    own.append(L.size(S,r['cond']))
def go(rows):
    f='/tmp/pr_learn2/rows.jsonl'; open(f,'w').write('\n'.join(map(json.dumps,rows))); subprocess.run([sys.executable,'-B',H+'/replay.py','--rows','early','--inputs',f,'--json','/tmp/pr_learn2/r.json'],check=True,capture_output=True); return json.load(open('/tmp/pr_learn2/r.json'))['btc']
a=go(new); b=go(new[:400]); q=lambda z,n:list(z['running rule, recomputed']['sizes'].values()); print('running rule: different sizes used',len(set(own)),'equals the original learner',np.allclose(q(a,0),own)); v=[x|{} for x in new]; exec("for i in range(415,700): v[i]=v[i]|dict(gain=-v[i]['gain'])"); c=go(v)
for n in ('P1','P1-D'): x,y=[np.array(list(z[n]['sizes'].values())) for z in (a,c)]; print(n,'shorter file, same sizes',np.allclose(x[:400],list(b[n]['sizes'].values())),'| rows changed from 415 on leave sizes up to 416',np.allclose(x[:417],y[:417]),'and moves later ones',not np.allclose(x,y),'| different sizes used',len(set(x)),'| on version 6 book',a[n].get('gain_on_version6_book'))
