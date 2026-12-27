"""Cycle 2 on development: slow deaths; discounted evidence; brothers; publication; probe; sharing."""
from rules import *
L=load('dev');fam={x['name']:x['fam'] for x in L};P0=panel(L,[hold(x) for x in L]);hb=book(P0,fam);hf=pool(P0,fam);O={};VR=[1/vratio(x) for x in L];print('median variance ratio by family',pd.Series([1/v[-1] for v in VR]).groupby([x['fam'] for x in L]).median().round(2).to_dict())
def show(k,W,probe=0.):
    W=[np.maximum(w,probe) for w in W];P=panel(L,W);b=book(P,fam);d=boot(b-hb);d2=boot((b-hb)['2003':]);on=np.mean([w[x['adm']:].mean() for x,w in zip(L,W)]);sw=np.mean([np.abs(np.diff(w[x['adm']:])).sum()/((len(w)-x['adm'])/x['A']) for x,w in zip(L,W)]);c=b.cumsum();byf=((pool(P,fam)-hf).mean()*12).round(1)
    O[k]=dict(itself=round(b.mean()*12,2),less_hold=d,since2003=d2,on=round(on,2),switch_y=round(sw,2),fall=round(float((c.cummax()-c).max()),1),sharpe=round(float(b.mean()/max(b.std(),1e-9)*12**.5),2),fam=byf.to_dict());print(f"{k:46s} {d['pts']:5.2f} ({d['se']:.2f}) since 2003 {d2['pts']:5.2f} ({d2['se']:.2f}) on {on:.2f} sw {sw:.2f} fall {O[k]['fall']:4.1f} SR {O[k]['sharpe']:.2f} |",' '.join(f'{v:4.1f}' for v in byf.values),flush=True)
show('HOLD',[hold(x) for x in L]);show('fall 3 back',[fall(x,3) for x in L]);show('CUSUM 3 back',[cusum(x,3) for x in L]);show('last 3 y',[ndays(x,3) for x in L])
E0={}
for rate in (.02,.05,.1,.2,.4):
    for te in (0,1): E0[rate,te]=[post(x,rate,te=v if te else None)[0] for x,v in zip(L,VR)];show(f'filter rate {rate} discount {te}',[band(x,e) for x,e in zip(L,E0[rate,te])])
for ma,sa,p0,md in ((.5,.5,.5,-.2),(.8,.5,.3,-.2),(.8,.5,.7,-.2),(.8,.5,.5,0.),(.8,.5,.5,-.5),(1.2,.7,.5,-.2)): show(f'rate .1, alive {ma}/{sa}, dead {p0} at {md}',[band(x,post(x,.1,p0,ma,sa,md)[0]) for x in L])
for rate in (.05,.1):
    Bf=brothers(L,lambda y:post(y,rate,ma=1.2,sa=.8)[0])
    for beta in (.3,.5,.7,1.): show(f'BROTHERS rate {rate} weight {beta}',[band(x,mixb(e,f,beta)) for x,e,f in zip(L,E0[rate,0],Bf)])
for pub in (.3,.6,1.): show(f'CAUSE publication, chance {pub}',[band(x,post(x,.1,pub=pub)[0]) for x in L])
show('PROBE .1 on filter .1',[band(x,e) for x,e in zip(L,E0[.1,0])],.1)
# stop for good against restart: what does watching a stopped income earn?
show('filter .1, never restarted',[np.where(np.arange(len(e))<x['adm'],1.,np.r_[np.ones(x['adm']),np.minimum.accumulate(band(x,e)[x['adm']:])]) for x,e in zip(L,E0[.1,0])])
# sharing: same money, more to the stronger belief, inside each family
e=pd.DataFrame({x['name']:pd.Series(np.maximum(shift2(q,.5),0)[x['adm']:],x['day'][x['adm']:]) for x,q in zip(L,E0[.1,0])});W=[]
for x in L:
    b=[y['name'] for y in L if y['fam']==x['fam']];m=e[b].mean(axis=1).reindex(x['day']).values;w=np.nan_to_num(np.minimum(e[x['name']].reindex(x['day']).values/np.maximum(m,1e-9),3.));k=21;w=np.repeat(w[::k],k)[:len(w)];W.append(w)      # renewed monthly
show('SHARE by belief, same money per family',W);json.dump(O,open('out/c2.json','w'),indent=1)
