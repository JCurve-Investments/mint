"""Read-only replay of learner 2 (P1 and P1-D) beside the running learner, on the rows it has stored.
  git fetch origin claude/project-thread-9qlxga claude/project-thread-5ehhq1      (optional: newer rows)
  python3 -B research/preserve/learn2/replay.py [--rows live|early] [--json FILE]
Reads with `git show/archive`, never checks out, writes nothing in the repository (only --json FILE, if asked, outside the running learner's folders).
  9qlxga: research/intelligence/{live|early}/inputs.jsonl  finished rows (gain, weight, costs, situations as logged in time); sizes.jsonl  situations of the next day
          research/intelligence/data/*.json                the frozen past to 30 June 2025, from which every learner starts
  5ehhq1: research/dd/forward200/log/{decisions,daily}.csv version 6's kind of Bitcoin book ("200-day rule": brake and 200-day halving), to lay the sizes on
The months July 2025 to the launch teach nothing, as in the running test. The size of a row knows only rows up to two before it."""
import sys,os,json,hashlib,io,csv,subprocess,tempfile,argparse; sys.dont_write_bytecode=True; os.environ.setdefault('NUMBA_CACHE_DIR',tempfile.gettempdir()+'/learn2_numba')
H=os.path.dirname(os.path.abspath(__file__)); a=argparse.ArgumentParser(); a.add_argument('--rows',default='live',choices=['live','early']); a.add_argument('--json'); a.add_argument('--repo',default=H+'/../../..'); a.add_argument('--learner',default='origin/claude/project-thread-9qlxga'); a.add_argument('--book',default='origin/claude/project-thread-5ehhq1'); a.add_argument('--inputs',help='a file of rows instead of the stored one (test only)'); O=a.parse_args()
sh=lambda *c:subprocess.run(['git','-C',O.repo,*c],capture_output=True,check=True).stdout
Z=json.load(open(H+'/FROZEN2.json')); assert hashlib.sha256(open(H+'/soft2.py','rb').read()).hexdigest()==Z['code']['soft2.py'],'learner 2 is not the frozen code'
T=tempfile.mkdtemp(); subprocess.run(['tar','x','-C',T],input=sh('archive',O.learner,'research/intelligence'),check=True); I=T+'/research/intelligence'
s=open(H+'/../../playground/learn/jl0.py').read(); assert s.count("I0='/tmp/ac_learn/research/intelligence'")==1; os.makedirs(T+'/m'); open(T+'/m/jl0.py','w').write(s.replace("I0='/tmp/ac_learn/research/intelligence'",f'I0={I!r}')); sys.path[:0]=[T+'/m',H]
import numpy as np
import jl0,soft2,learner as L
def stored(name):
    try: q=[json.loads(x) for x in sh('show',f'{O.learner}:research/intelligence/{O.rows}/{name}.jsonl').decode().splitlines()]
    except subprocess.CalledProcessError: return []
    prev='0'*16
    for r in q:
        assert r['prev']==prev and r['hash']==hashlib.sha256(json.dumps({k:v for k,v in r.items() if k!='hash'},sort_keys=True).encode()).hexdigest()[:16],f'{name}: a row was altered'
        prev=r['hash']
    return q
def pay(m,g,w,f,u):
    x=np.zeros(len(g)); m0,w0=1.,0.
    for j in range(len(g)): x[j]=(m[j]-1)*(g[j]-w[j]*f[j])-(abs(m[j]-m0)*w[j]*u[j] if w0 else 0.); m0,w0=m[j],w[j]
    return x
def six():
    """day -> gain, weight, funding of the 200-day-rule Bitcoin book, recounted from its own log with the running learner's own function"""
    import live; F='research/dd/forward200/'; get=lambda p:sh('show',f'{O.book}:{F}{p}').decode(); D=[r for r in csv.DictReader(io.StringIO(get('log/decisions.csv'))) if r['model']=='200-day rule']; B=dict(decisions=D,btc=json.loads(get('data/btc_6h.json'))); out={}
    for r in csv.DictReader(io.StringIO(get('log/daily.csv'))):
        try: out[r['day']]=(*live.frozen_btc(B,r['day']),live.funding(r['note']))
        except (KeyError,StopIteration) as e: print('  no full day in the book log:',r['day'],type(e).__name__)
    return out
S,D1,P=Z['settings'],{},dict(btc=365,gold=252); P1=Z['P1']['settings']; past=jl0.reals(); new=[json.loads(x) for x in open(O.inputs)] if O.inputs else stored('inputs'); nxt=stored('sizes'); zero=dict.fromkeys(L.CONDS,False); book=six(); out={}
print(f"rows of the running learner ({O.rows}): {len(new)}; 200-day-rule book: {len(book)} days")
for x in P:
    old=[r for r in past[x] if r['date']<='2025-06-30']; add=[r for r in new if r['asset']==x]; wait=[r for r in nxt if r['asset']==x and r['for']>(add[-1]['date'] if add else '')]
    gap=dict(gain=0.,weight=0.,finance=0.,unit_cost=0.,cond=zero,prev_cond=zero); R=old+[gap]+add+[gap|dict(cond=wait[-1]['cond'],prev_cond=add[-1]['cond'] if add else zero) if wait else gap]; A=jl0.arr(R); k=len(old)+1; e=k+len(add); d={}
    for nm,q in (('P1',soft2.run(A,P[x],**P1)),('P1-D',soft2.run(A,P[x],**S)),('running rule, recomputed',jl0.run(A,P[x]))):
        m=q[1]; g,w,f,u=[z[k:e] for z in A[:4]]; d[nm]=dict(days=len(add),gain_on_best_mint=float(pay(m[k:e],g,w,f,u).sum()*100),cut_days=int(((m[k:e]<1)&(w>0)).sum()),next_size=float(m[-1]) if wait else None,sizes={r['date']:float(v) for r,v in zip(add,m[k:e])})
        if nm!='running rule, recomputed': d[nm]|=dict(belief={c:round(float(100*v),2) for c,v in zip(L.CONDS,q[4][-1])},proven=[(R[int(z[0])].get('date'),str(jl0.MENU[int(z[1])])) for z in q[3] if z[2]==3])
        if x=='btc' and add:
            y=[(i,*book[r['date']]) for i,r in enumerate(add) if r['date'] in book]
            if y: i,g6,w6,f6=map(np.array,zip(*y)); d[nm]['gain_on_version6_book']=float(pay(m[k:e][i.astype(int)],g6,w6,f6,u[i.astype(int)]).sum()*100)
    if add: d['size really logged']={r['date']:r['size']['adaptive'] for r in add}; d['largest gap to the logged size']=max(abs(r['size']['adaptive']-d['running rule, recomputed']['sizes'][r['date']]) for r in add)
    out[x]=d; print(x,'next day',wait[-1]['for'] if wait else 'none'); [print('  ',k_,{a:b for a,b in v.items() if a!='sizes'} if isinstance(v,dict) and 'days' in v else v) for k_,v in d.items()]
if O.json: assert '/research/intelligence' not in os.path.abspath(O.json); json.dump(out,open(O.json,'w'),indent=1)
import shutil; shutil.rmtree(T)
