"""Forms A, B, C and base on single trades: only the orders that hold a slot, real sizes for accounts of $20,000, $200,000 and $1 million, price priority, delay, queue. usage: formfill.py b|o"""
from port import *
import fillsim as fs
from confirm import load_,FORMS
from strict import book
import warnings;warnings.filterwarnings('ignore')
k=sys.argv[1];y0=dict(b='2018-01-01',o='2023-01-01',c='2020-08-01')[k];O={}
def pick(k):
    R=[]
    D={d:load_(k,d) for d in(.08,.12,.16)}
    for f,legs in FORMS.items():
        for l,(dep,ex,w,cap) in enumerate(legs):
            r,c,o,cp=D[dep];px,xt,J=o[ex]
            if w=='n': w=.10/r.nset.max()
            z=book(r,xt,w,cap=cap,key='nears');q=r[z][['sym','ts','e','ref','g','age','nset']].copy();q['bar']=(px-c)[z];q['form']=f;q['leg']=l;q['xt']=xt[z];q['dep']=dep;q['w']=w;q['frac_goal']=.5 if ex=='half' else 1.;R.append(q)
    r=pd.concat(R,ignore_index=True);r['P']=r.ref*(1-r.dep);return r[r.ts>=pd.Timestamp(y0).value//10**6]
src=open(fs.__file__).read()          # same simulator, depth and exit goal as arguments
ns={};code=src[src.index('def sec('):src.index("MODELS=[")].replace('def sim(ms,p,q,sell,ev,size,delay,qk,Q0,scale):','def sim(ms,p,q,sell,ev,size,delay,qk,Q0,scale,MU,GOAL):').replace('goal=e+.5*(ref-e)','goal=e+GOAL*(ref-e)');exec('from base import *\n'+code,ns)
E=pick(k);E['d']=pd.to_datetime(E.ts,unit='ms').dt.strftime('%Y-%m-%d');RR=[];miss=0
ACC=(20000,200000,1000000);MOD=[('price priority',0,0),('5 s late',5,0),('60 s late',60,0),('behind the book',0,1),('behind 2 books',0,2)]
sc={}
if os.path.exists(R3+f'fs_{k}.parquet'): sq=pd.read_parquet(R3+f'fs_{k}.parquet',columns=['sym','ts','sc']).drop_duplicates(['sym','ts']);sc=dict(zip(zip(sq.sym,sq.ts//86400000),sq.sc))
else:                                 # fresh set: fetch the trades of the chosen orders first (no displayed depth used)
    import ticks;from concurrent.futures import ThreadPoolExecutor
    J=[(k,s,d,[(int(a)-1200000,int(b)+300000) for a,b in zip(g.ts,g.xt)]) for (s,d),g in E.groupby(['sym','d'])];ticks.depth=lambda *a:None
    with ThreadPoolExecutor(8) as ex: print('trade files',len(J),'got',sum(v>=0 for v in ex.map(ticks.one,J)))
for (s,d),g in E.groupby(['sym','d']):
    f=D3+f'tk/{k}_{s}_{d}.npz'
    if not os.path.exists(f): miss+=len(g);continue
    z=np.load(f);ms,p,q,sell=z['ms'],z['p'],z['q'].astype('f8'),z['sell'];fd=D3+f'dp/{k}_{s}_{d}.parquet';dp=pd.read_parquet(fd) if os.path.exists(fd) else None
    for ev in g.itertuples():
        t=int(ev.ts);left=5-((t//60000-1)%5);ev=ev._replace(e=ev.e);pp=[ev.P]*left+[np.nan]*(31-left);E2=type('X',(),dict(ts=t,Ppath=pp,age=ev.age))
        i,j=np.searchsorted(ms,[t,t+60000])
        if j<=i: miss+=1;continue
        pl=max(t-((t//60000-1)%5)*60000,t-max(int(ev.age)-1,0)*60000);i0=max(np.searchsorted(ms,pl)-1,0);Q0=ns['queue'](dp,pl,1-ev.P/p[i0])[0]
        for n,dl,qk in MOD:
            for a in(ACC if n=='price priority' else ACC[1:2]):
                x=ns['sim'](ms,p,q,sell,E2,ev.w*a,dl,qk,Q0,sc.get((s,t//86400000),1.),ev.dep,ev.frac_goal)
                if x is None : continue
                fee=((.0025 if x['taker'] else .001)+.001) if k in 'bc' else ((.0005 if x['taker'] else .0002)+.0005);RR.append(dict(form=ev.form,model=n,acc=a,ts=t,w=ev.w,frac=x['frac'],net=(x['px']/x['e']-1-fee) if x['frac']>0 else 0.,bar=ev.bar))
R=pd.DataFrame(RR);print(k,'orders without trades on file',miss,'of',len(E))
for f in FORMS:
    for (n,a),q in R[R.form==f].groupby(['model','acc'],sort=False):
        s=st(ser(q.ts,q.w*q.frac*q.net),y0);b=st(ser(q.ts,q.w*q.bar),y0);z=q[q.frac>0];O[f'{k} {f} {n} {a}']=dict(s,fill=q.frac.mean(),bar=b['pts'],net=100*np.average(z.net,weights=z.frac));print(f"{f:5s}{n:16s} ${a:<8d} orders {len(q):5d} filled {q.frac.mean():.2f} net {100*np.average(z.net,weights=z.frac):.2f}% | points {s['pts']:.2f} ({s['se']:.2f}); bar model, same orders {b['pts']:.2f}; worst day {s['worst']:.2f}")
json.dump(O,open(O3+f'formfill_{k}.json','w'),indent=1,default=float)
