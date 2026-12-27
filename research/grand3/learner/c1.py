"""Cycle 1: every rule on the development families."""
from rules import *
import sys
L=load('dev');fam={x['name']:x['fam'] for x in L};F=sorted(set(fam.values()));A={x['name']:x for x in pickle.load(open(RUN+'dev.pkl','rb'))}
TH={f:fit([x for x in A.values() if x['fam']!=f and x['fam']!='coin signals' or (x['fam']=='coin signals' and f!='coin signals' and x['name'].endswith('+'))]) for f in F};print({k:v.round(2).tolist() for k,v in TH.items()})
R={'HOLD':hold,'CASH':cash}
for l in (.25,.5,1,2,3,5): R[f'last {l} y above 0']=lambda x,l=l:ndays(x,l)
for X in (.5,1,1.5,2,3): R[f'fall {X} swings, back']=lambda x,X=X:fall(x,X);R[f'fall {X} swings, for good']=lambda x,X=X:fall(x,X,False)
for b in (1,2,3,4): R[f'CUSUM {b}, back']=lambda x,b=b:cusum(x,b);R[f'CUSUM {b}, for good']=lambda x,b=b:cusum(x,b,False)
for b in (.95,.8,.5): R[f'BAYES {b}']=lambda x,b=b:bayes(x,b)
for h in (0,.1,.2): R[f'change-point, generic, hurdle {h}']=lambda x,h=h:bocpd(x,h);R[f'META, hurdle {h}']=lambda x,h=h:meta(x,TH[x['fam']],h)
for e in (.02,.05,.1): R[f'fixed share {e}']=lambda x,e=e:fixshare(x,e)
O={};H=panel(L,[hold(x) for x in L]);hb=book(H,fam);S={}
for k,f in R.items():
    W=[f(x) for x in L];P=panel(L,W);b=book(P,fam);d=boot(b-hb);on=np.mean([w[x['adm']:].mean() for x,w in zip(L,W)]);sw=np.mean([np.abs(np.diff(w[x['adm']:])).sum()/((len(w)-x['adm'])/x['A']) for x,w in zip(L,W)])
    c=b.cumsum();byf=((pool(P,fam)-pool(H,fam)).mean()*12).round(1);O[k]=dict(itself=round(b.mean()*12,2),less_hold=d,on=round(on,2),switch_y=round(sw,2),fall=round(float((c.cummax()-c).max()),1),sharpe=round(float(b.mean()/b.std()*12**.5) if b.std()>0 else 0,2),fam=byf.to_dict());S[k]=b
    print(f"{k:34s} itself {O[k]['itself']:5.2f} less hold {d['pts']:5.2f} ({d['se']:.2f}) on {on:.2f} sw {sw:.2f} fall {O[k]['fall']:5.1f} SR {O[k]['sharpe']:.2f} |",' '.join(f'{v:5.1f}' for v in byf.values),flush=True)
print(byf.index.tolist());hf=(pool(H,fam).mean()*12).round(1);print('hold by family',hf.to_dict());O['hold by family']=hf.to_dict();O['priors']={k:v.tolist() for k,v in TH.items()};json.dump(O,open('out/c1.json','w'),indent=1)
