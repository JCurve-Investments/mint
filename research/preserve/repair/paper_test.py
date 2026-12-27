"""python3 -B paper_test.py : the running paper programs, copied from their branches to a temporary folder, on an artificial forced closing. Nothing of theirs is changed or run for real."""
import sys,os,subprocess,importlib.util,time; T0=time.time(); sys.dont_write_bytecode=True
from datetime import date,timedelta
from lib import *
import pandas as pd
B={'refine':('xkvkx8','research/refine/forward/refined.py'),'compare':('vwnqja','research/compare')}
def out(branch,path,d): os.makedirs(d,exist_ok=True); a=subprocess.run(['git','-C',ROOT,'archive','origin/claude/project-thread-'+branch,path],capture_output=True,check=True); subprocess.run(['tar','x','-C',d],input=a.stdout,check=True)
def load(name,f): s=importlib.util.spec_from_file_location(name,f); m=importlib.util.module_from_spec(s); sys.modules[name]=m; s.loader.exec_module(m); return m
out(*B['refine'],TMP+'/p1'); out(*B['refine'],TMP+'/p2'); out(*B['compare'],TMP+'/p3')
subprocess.run(['patch','-p1','-s','-f','-i',HERE+'/refined_NOT_APPLIED.patch'],cwd=TMP+'/p2',check=True)
R1=load('refined_was',TMP+'/p1/'+B['refine'][1]); R2=load('refined_repaired',TMP+'/p2/'+B['refine'][1]); sys.path.insert(0,TMP+'/p3/research/compare/early'); import early as Y
CM=Y.C; assert open(TMP+'/p3/research/compare/forward/refined.py').read()==open(TMP+'/p1/'+B['refine'][1]).read()
START,ONE=R1.START,timedelta(1)
def days_of(p,H=None,L=None,size=0.,gold=0.,vol=.04,m=None,mH=None):
    """what the program would have saved for each day; p hourly, 24n+1"""
    n=(len(p)-1)//24; m=p if m is None else m; H=np.maximum(m[1:],m[:-1]) if H is None else H; L=np.minimum(m[1:],m[:-1]) if L is None else L; sz=np.full(4*n,float(size)) if np.isscalar(size) else size; o=[]
    for i in range(n):
        d=START+i*ONE; s=slice(24*i,24*i+25); h=slice(24*i,24*i+24); g=[[str(d),100.,gold]] if R1.nyse(d) else []
        r=dict(day=str(d),price=list(map(float,p[s])),contract=list(map(float,m[s])),high=list(map(float,H[h])),low=list(map(float,L[h])),size=list(map(float,sz[4*i:4*i+4])),vol=[vol]*4,gap=[None]*4,funding=.03,bill=.03/365,best_mint=0.,gold=g,funds=[[a,1.,c] for a,b,c in g],notes=[],fund_notes=[],crash=0.)
        if i==0: r|=dict(gold_before=[str(d-ONE),100.,gold],funds_before=[str(d-ONE),1.,gold])
        o.append(r)
    return o
LOG=[]
def watch(cls):
    """notes every closing, reopening and delivery"""
    b,h,dl=cls.bitcoin,cls.hour,cls.deliver
    def bitcoin(s,px,*a,**k):
        was=s.bare; b(s,px,*a,**k)
        if was and not s.bare: LOG.append(('reopen',px,s.dollars,id(s)))
    def hour(s,*a):
        c=s.closed; h(s,*a)
        if s.closed>c: LOG.append(('close',a[0],s.dollars,id(s)))
    def deliver(s,hr,px):
        m=s.moves; dl(s,hr,px)
        if s.moves>m: LOG.append(('money',px,s.dollars,id(s)))
    cls.bitcoin,cls.hour,cls.deliver=bitcoin,hour,deliver
for z in(R1.Account,R2.Account,CM.F.Account): watch(z)
class Fixed(Y.View):
    def __init__(s,name,*a): super().__init__(name,*a); s.repaired=True
def early_rows(name,view,days,cls=None):
    per=Y.Period('official'); keep=Y.View; Y.View=cls or keep
    try: return [r for r,_ in Y.trend_rows(per,name,view,days)]
    finally: Y.View=keep
FORMS={'FWD-REFINED':lambda D:[r for r in R1.walk(D) if r['book']=='refined'],'FWD-REFINED repaired':lambda D:[r for r in R2.walk(D) if r['book']=='refined'],
 'FWD-COMPARE GROWTH':lambda D:[r for r,_ in CM.trend_walk(CM.GROWTH,D)],'FWD-COMPARE full trend':lambda D:[r for r,_ in CM.trend_walk(CM.FULL,D)],
 'one-market refined MINT, Bitcoin':lambda D:early_rows(Y.MINT,'bitcoin',D),'one-market refined MINT, Bitcoin, repaired':lambda D:early_rows(Y.MINT,'bitcoin',D,Fixed),'one-market GROWTH, Bitcoin':lambda D:early_rows(CM.GROWTH,'bitcoin',D),'one-market full trend, Bitcoin':lambda D:early_rows(CM.FULL,'bitcoin',D),'one-market refined MINT, gold':lambda D:early_rows(Y.MINT,'gold',D)}
def go(form,D):
    LOG.clear(); W=[x for x in FORMS[form](D)]; e=[1e4]+[float(r['equity']) for r in W]; L=list(LOG)
    L=[z for z in L if z[3]==L[0][3]]                                          # FWD-REFINED's second account repeats the first
    kinds=[k for k,*_ in L]; bad=0; cash=True
    for k in kinds:
        if k=='close': cash=False
        elif k=='money': cash=True
        elif not cash: bad+=1
    return dict(end=e[-1]/1e4,low=min(e)/1e4,closed=sum(int(r['closed_by_exchange']) for r in W),without_cash=bad,seq=' '.join({'close':'X','reopen':'o','money':'$'}[k] for k in kinds)[:90])
def shock(J,at,days=30,back=None,spike=False,noise=0.,seed=0):
    n=24*days; p=np.full(n+1,100.); H=None
    if spike: H=np.maximum(p[1:],p[:-1]).copy(); H[at]=100*J; return p,H                    # the exchange's own price alone jumps for a moment
    p[at+1:]=100*J
    if back: p[at+1+back[0]:]=100*back[1]
    if noise: p=p*np.exp(noise*np.random.default_rng(seed).standard_normal(n+1))
    H=None if not noise else np.maximum(p[1:],p[:-1])*(1+noise); return p,H
def table(D): return pd.DataFrame({f:go(f,D) for f in FORMS}).T
if __name__=='__main__':
    pd.set_option('display.width',230); pd.set_option('display.max_columns',30); pd.set_option('display.max_colwidth',60); pd.set_option('display.max_rows',500)
    # 1. nothing changes without a closing
    g=np.random.default_rng(1); n=0
    for k in range(20):
        p=100*np.exp(np.cumsum(.008*g.standard_normal(24*60+1))); D=days_of(p,size=np.repeat(g.choice([0,.2,.5,.85],size=60),4),gold=.5); a,b=list(R1.walk(D)),list(R2.walk(D)); assert a==b and not any(int(r['closed_by_exchange']) for r in a); n+=len(a)
    print('refined_NOT_APPLIED.patch: every row the same without a closing,',n,'rows')
    # 2. one closing on Friday 8 January 2027, 17:00 UTC, an hour after the daily check
    H0=24*7+17
    for nm,k,gd in(('jump to 2.6 times, then flat',dict(J=2.6,at=H0),0.),('jump to 2.6 times, then hourly swing 1%',dict(J=2.6,at=H0,noise=.01),0.),('jump to 5 times, then flat, gold full',dict(J=5.,at=H0),.85),('jump to 2.6 times, back to the start after 20 hours',dict(J=2.6,at=H0,back=(20,1.)),0.),('false price of 2.6 times for a moment',dict(J=2.6,at=H0,spike=True),0.)):
        p,H=shock(**k); print('\n'+nm); print(table(days_of(p,H,gold=gd)).to_string())
    # 3. every hour of three weeks (holidays 1 and 18 January), four sizes, price stays / swings / falls back
    O=[]; pairs={'FWD-REFINED':'FWD-REFINED repaired','one-market refined MINT, Bitcoin':'one-market refined MINT, Bitcoin, repaired'}
    for at in range(24*4,24*21,5):
        for J in(2.55,3.,4.):
            for nm,k in(('flat',{}),('swing 1%',dict(noise=.01)),('falls back after 20 h',dict(back=(20,1.)))):
                p,H=shock(J,at,days=30,seed=at,**k); D=days_of(p,H)
                for a,b in pairs.items(): x,y=go(a,D),go(b,D); O.append((a,nm,J,at,x['without_cash'],x['closed'],y['closed'],x['end'],y['end'],x['end']-y['end']))
    O=pd.DataFrame(O,columns='account after J hour reopened_without_cash closed closed_rep end end_rep gain'.split()); print('\nas it is less repaired, share of the starting money'); print(O.groupby(['account','after','J']).agg(most_reopenings=('reopened_without_cash','max'),most_closings=('closed','max'),closings_rep=('closed_rep','max'),worst=('gain','min'),mean=('gain','mean'),best=('gain','max'),lowest_end=('end','min'),lowest_end_rep=('end_rep','min')).round(3).to_string())
    # 4. how far must the price rise since the last refill
    for f in('FWD-REFINED','FWD-COMPARE GROWTH','FWD-COMPARE full trend','one-market refined MINT, Bitcoin'):
        lo,hi=1.2,4.
        for _ in range(14): m=(lo+hi)/2; lo,hi=(lo,m) if go(f,days_of(*shock(m,H0,days=12)))['closed'] else (m,hi)
        print('least rise that closes, fresh account, no Bitcoin held:',f,round(hi,3))
    print(round(time.time()-T0),'s')
