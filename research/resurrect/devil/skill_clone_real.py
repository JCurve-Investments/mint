"""Uncounted, exploratory: does the no-bet result change when the frozen clone is loosened or learns one market alone?"""
import sys; sys.path.insert(0,'/home/user/wt/res/research/resurrect/clone3')
from real import *
F=json.load(open(HERE+'/out/frozen1.json'))['bayes']; al=np.arange(len(OLD))
def go(d,p,i,a,tag,K_=F['K'],st=60):
    B,f,_=K.run('bayes',d,p,st); b,t,o=account(d,f,K_); k=d['weeks']>=a; S=lambda x:x[i][:,k].sum(0)*.10/(b[i][:,k].sum(0).std()*52**.5); G=CM.gain(S(b),S(t),52,13,B=1000); print(tag,p,'bet',round(float(np.abs(o[i][:,k]).mean()),4),'gain',round(G['gain'],2),'se',round(G['se'],2),'max|b|',round(float(np.abs(B[:,k]).max()),3),[d['clues'][j] for j in np.argsort(-np.abs(B[:,k]).max(1))[:3]],flush=True)
P_=[F['setting'],[.1,.04,1e6,99.],[.1,.08,260.,99.],[.3,.08,1e6,99.],[.3,.15,1e6,99.]]
d=panel(OLD); print('independent markets',json.load(open(HERE+'/out/real.json'))['independent_markets'])
for m,a in(('BTC','2016'),('GC','2013')):
    q=panel([m])
    for p in P_: go(q,p,np.array([0]),a,m+' alone',st=int(q['live'][0].argmax())+2)
