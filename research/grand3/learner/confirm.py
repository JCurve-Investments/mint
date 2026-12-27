"""One look. usage: confirm.py dev (dry run) | conf"""
from rules import *
import sys
which=sys.argv[1];L=load(which);fam={x['name']:x['fam'] for x in L};P0=panel(L,[hold(x) for x in L]);hb=book(P0,fam);hf=pool(P0,fam);O={}
for x in L: x['label']=label(x)
lab=pd.DataFrame([dict(fam=x['fam'],name=x['name'],adm=x['day'][x['adm']].year,died=x['day'][x['label']['tau']].year,**x['label']) for x in L]).drop(columns='tau');print(lab.groupby(['fam','kind']).size().unstack(fill_value=0).to_string());O['labels']=lab.round(2).to_dict('records')
E=[post(x)[0] for x in L];S=lambda k,W:report(k,L,W,hb,hf,fam,O);B={}
B['HOLD']=S('HOLD',[hold(x) for x in L]);B['share']=S('SHARE by filter (chosen)',share(L,[shift2(e,.5) for e in E]));B['simple']=S('SHARE by last 3 years (simple rival)',share(L,[srmean(x,3) for x in L]));B['filter']=S('filter, stop only (chosen monitor)',[band(x,e) for x,e in zip(L,E)])
T={'T1 share by filter less HOLD':boot(B['share']-hb),'T2 share by filter less share by 3 years':boot(B['share']-B['simple']),'T3 stop filter less HOLD':boot(B['filter']-hb)}
ps=sorted(T,key=lambda k:T[k]['p']);m=0
for i,k in enumerate(ps): m=max(m,min(1,T[k]['p']*(3-i)));T[k]['holm']=round(m,4);T[k]['upper95']=round(T[k]['pts']+1.96*T[k]['se'],2);T[k]['verdict']='pass' if m<.05 else ('fail' if T[k]['upper95']<1 else 'cannot tell')
print('REGISTERED',which);[print('  ',k,v) for k,v in T.items()];O['registered']=T
print('described only');q=lambda k,W:B.__setitem__(k,S(k,W))
q('CASH',[cash(x) for x in L]);q('fall 3 back',[fall(x,3) for x in L]);q('fall 1 back',[fall(x,1) for x in L]);q('CUSUM 3 back',[cusum(x,3) for x in L]);q('CUSUM 3 for good',[cusum(x,3,False) for x in L]);q('last 6 months',[ndays(x,.5) for x in L]);q('last 3 y',[ndays(x,3) for x in L]);q('BAYES 95',[bayes(x) for x in L]);q('BAYES 50',[bayes(x,.5) for x in L]);q('SHARE by all years',share(L,[srmean(x) for x in L]))
bf=brothers(L,lambda y:post(y,.1,ma=1.2,sa=.8)[0]);q('BROTHERS .3',[band(x,mixb(e,f,.3)) for x,e,f in zip(L,E,bf)]);q('CAUSE publication .6',[band(x,post(x,pub=.6)[0]) for x in L]);q('PROBE .1',[np.maximum(band(x,e),.1) for x,e in zip(L,E)])
if which=='conf':
    q('CAUSE: hold while the screen pays, else filter',[band(x,x['screen']/.05*1.) if 'screen' in x else band(x,e) for x,e in zip(L,E)])
F=sorted(set(fam.values()));O['leave one family out']={f:{k:boot(pool(panel([x for x in L if x['fam']!=f],[w for x,w in zip(L,W) if x['fam']!=f]),{k:v for k,v in fam.items() if v!=f}).mean(axis=1).dropna()-pool(P0,fam).drop(columns=f).mean(axis=1).dropna())['pts'] for k,W in (('share',share(L,[shift2(e,.5) for e in E])),('stop',[band(x,e) for x,e in zip(L,E)]))} for f in F};print(O['leave one family out'])
sw=lambda b:b*10/(b.std()*12**.5);O['equal swing, share less HOLD']=boot(sw(B['share'])-sw(hb));O['equal swing, share less simple']=boot(sw(B['share'])-sw(B['simple']));O['equal swing, stop less HOLD']=boot(sw(B['filter'])-sw(hb));print({k:v for k,v in O.items() if k.startswith('equal')})
f2=(hf.mean()*12).round(1).to_dict();O['hold by family']=f2;print('hold by family',f2);O['months']=len(hb);O['first']=str(hb.index[0])[:7];R=np.random.default_rng(3)
# negative control: rule from one income applied to another's days (time shuffled by 5-year turns), so nothing can be known
pl=[]
for i in range(20):
    Wp=[np.r_[np.ones(x['adm']),np.roll(w[x['adm']:],int(R.integers(5*x['A']//2,max(len(w)-x['adm']-5*x['A']//2,5*x['A']//2+1))))] for x,w in zip(L,[band(x,e) for x,e in zip(L,E)])];pl.append(float((book(panel(L,Wp),fam)-hb).mean()*12))
O['placebo: stop rule turned in time']=[round(np.mean(pl),2),round(np.std(pl),2)];print('placebo stop rule turned in time, mean and spread',O['placebo: stop rule turned in time'])
json.dump(O,open(f'out/confirm_{which}.json','w'),indent=1,default=float)
