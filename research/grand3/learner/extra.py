"""After the look, description only: why did the screen rule fail for funding? does rarer renewal save the sharing rule's costs? are quick-reverting incomes judged too slowly?"""
from rules import *
from rules import _hyst
O={}
L=[x for x in load('conf') if x['fam'] in('coin funding','currency carry')];fam={x['name']:x['fam'] for x in L}
for f in('coin funding','currency carry'):
    M=[x for x in L if x['fam']==f];A=M[0]['A'];hb=panel(M,[hold(x) for x in M]).mean(axis=1).dropna()
    def go(k,W): sw=np.mean([np.abs(np.diff(w[x['adm']:])).sum()/((len(w)-x['adm'])/A) for x,w in zip(M,W)]);O[f+', '+k]=dict(boot(panel(M,W).mean(axis=1).dropna()-hb),changes_a_year=round(float(sw),1));print(f,k,O[f+', '+k],flush=True)
    go('filter',[band(x,post(x)[0]) for x in M])
    for d in (1,30,90):
        for lo,hi in ((0,0),(0,.05)):
            W=[shift2(_hyst(pd.Series(x['screen']).rolling(d,min_periods=1).mean().values,np.full(len(x['z']),float(lo)),np.full(len(x['z']),float(hi)+1e-9)),1.) for x in M];go(f'screen averaged {d} days, in above {hi}, out below {lo}',W)
for w in('dev','conf'):
    L=load(w);fam={x['name']:x['fam'] for x in L};hb=book(panel(L,[hold(x) for x in L]),fam);E=[shift2(post(x)[0],.5) for x in L]
    for k in (21,63,126,252): O[f'{w}: share renewed every {k} days']=boot(book(panel(L,share(L,E,k=k)),fam)-hb);print(w,k,O[f'{w}: share renewed every {k} days'],flush=True)
    for k in (21,63,252): O[f'{w}: share by last 3 years renewed every {k} days']=boot(book(panel(L,share(L,[srmean(x,3) for x in L],k=k)),fam)-hb);print(w,'3y',k,O[f'{w}: share by last 3 years renewed every {k} days'],flush=True)
json.dump(O,open('out/extra.json','w'),indent=1,default=float)
