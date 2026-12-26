"""Clone3 attack: (a) own spike-and-slab against own plain data -> rule; (b) their exam worlds, fresh seeds, with and without the echo clue; (c) strengths lowered to what real clues show."""
import sys,json,numpy as np,pandas as pd,time
# (a) theory: one real clue, known noise 1, N = 52*years*markets, posterior weight al*mu > .01
def post(z,N,pi,tau):
    s=1/N**.5; b=z*s; v=1/(N+1/tau**2); mu=v*N*b; lo=np.log(pi/(1-pi))+.5*np.log(v/tau**2)+.5*mu**2/v; return mu/(1+np.exp(-lo))
def need(N,pi,tau):
    z=np.linspace(0,12,2401); g=post(z,N,pi,tau)>.01; return z[g.argmax()] if g.any() else np.nan
print("own rule: z that switches a clue on, by N; add .84 for 80% chance")
for pi,tau in((.1,.04),(.02,.04),(.1,.08)): print(pi,tau,{(y,m):round(float(need(52*y*m,pi,tau)),2) for y,m in((1,1),(3,1),(10,1),(1,5),(3,5),(10,5),(3,20),(10,20))})
from scipy.stats import norm
print('frequentist: 15 clues, 5% family false alarm two-sided z=',round(norm.isf(.025/15),2),'+.84 =',round(norm.isf(.025/15)+.84,2),'; at 1% a clue',round(norm.isf(.005)+.84,2))
M=pd.read_csv('/home/user/wt/res/research/resurrect/clone3/out/MAP.csv'); M['z']=M.strength*np.sqrt(52*M.years*M.markets); B=M[(M.learner=='bayes')&(M.strength>0)].copy()
B['bin']=pd.cut(B.z,[0,1,2,3,3.5,4,4.5,5,6,8,40]); print(B.groupby(['bin','years'],observed=True).discovery.mean().unstack().round(2).to_string()); print(B.groupby(['bin','markets'],observed=True).discovery.mean().unstack().round(2).to_string())
print(B[(B.z>3.6)&(B.z<4.6)][['strength','years','markets','z','discovery','gain_with_trend','gain_se']].to_string())
sys.path.insert(0,'/home/user/wt/res/research/resurrect/clone3'); import tour as T, clones3 as K
from worlds3 import *
P=params(); F=json.load(open(T.HERE+"/out/frozen1.json")); todo=('bayes','naive')
def specx(c,g,mode):
    s=T.spec(c,g)
    if 'noecho' in mode: s=[('noise',0.) if k=='echo' else (k,v) for k,v in s]
    if 'weak' in mode: s=[(k,v*.3) for k,v in s]      # .009 to .045: what the best real clues show
    return s
def run(mode,N,seed,dep=True,xc=None):
    R=[]
    for i in range(N):
        c=T.CL[i%5]; g=np.random.default_rng(seed+i); q=(i//5)%2; d=world(['sv','agents'][q],P,5,T.W,seed+i,specx(c,g,mode),dep=dep,xcorr=xc); r=dict(c=c,gen=['sv','agents'][q])
        for nm in todo:
            B,f,h=K.run(nm,d,F[nm]['setting'],T.START); out,o=K.trade(d,f,h,F[nm]['K']); s=T.score(d,B,out,o); r[nm]=s['gain']; ck=np.arange(T.EV+25,T.W,52)
            if nm=='bayes': r['echo_used']=(np.abs(B[np.array(d['kind'])=='echo'][:,ck])>.01).mean() if 'echo' in d['kind'] else np.nan
        R.append(r)
    R=pd.DataFrame(R); g=R.bayes; print(mode,'bayes',round(g.mean(),2),'se',round(g.std()/N**.5,2),'naive',round(R.naive.mean(),2),'diff',round((g-R.naive).mean(),2),round((g-R.naive).std()/N**.5,2),'median',round(g.median(),2),'share>0',round((g>0).mean(),2)); print(R.pivot_table(index='c',columns='gen',values='bayes').round(2).to_string()); print('echo used',R.groupby('gen').echo_used.mean().round(3).to_dict()); sys.stdout.flush()
t=time.time(); N=600
run('as registered',N,9100000); print(time.time()-t); run('noecho',N,9100000); run('noecho weak',N,9100000)
