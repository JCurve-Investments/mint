"""Cycle 3 on development: is the gain of sharing real, or does a plain average do it? What is kept in living and saved in dead incomes?"""
from rules import *
L=load('dev');fam={x['name']:x['fam'] for x in L};P0=panel(L,[hold(x) for x in L]);hb=book(P0,fam);hf=pool(P0,fam);O={}
for x in L: x['label']=label(x)
t=pd.DataFrame([dict(fam=x['fam'],name=x['name'],adm=x['day'][x['adm']].year,died=x['day'][x['label']['tau']].year,**x['label']) for x in L]);print(t.groupby(['fam','kind']).size().unstack(fill_value=0).to_string());print(t[t.kind=='dead'][['fam','name','adm','died','before','after']].round(2).to_string());O['labels']=t.drop(columns='tau').round(2).to_dict('records')
E=[post(x)[0] for x in L];Es=[shift2(e,.5) for e in E];S=lambda k,W:report(k,L,W,hb,hf,fam,O)
S('HOLD',[hold(x) for x in L]);S('CASH',[cash(x) for x in L]);S('fall 3 back',[fall(x,3) for x in L]);S('fall 1 back',[fall(x,1) for x in L]);S('CUSUM 3 back',[cusum(x,3) for x in L]);S('CUSUM 3 for good',[cusum(x,3,False) for x in L]);S('last 6 months',[ndays(x,.5) for x in L]);S('last 3 y',[ndays(x,3) for x in L]);S('BAYES 95',[bayes(x) for x in L]);S('BAYES 50',[bayes(x,.5) for x in L]);S('filter',[band(x,e) for x,e in zip(L,E)])
S('SHARE by filter',share(L,Es));S('SHARE by filter, across families too',share(L,Es,across=True));S('SHARE by filter, cap 1.5',share(L,Es,1.5))
for l in (None,1,3,5): S(f'SHARE by mean of {l or "all"} years',share(L,[srmean(x,l) for x in L]))
S('SHARE by all years AND filter stop',[w*np.where(np.arange(len(w))<x['adm'],1,band(x,e)) for x,w,e in zip(L,share(L,[srmean(x) for x in L]),E)])
S('one more day of delay: SHARE by filter',share(L,[np.r_[.5,e[:-1]] for e in Es]))
json.dump(O,open('out/c3.json','w'),indent=1,default=float)
