"""python3 run.py SEED : every line of the spec for one seed"""
from simA import *; import time; t0=time.time(); seed=int(sys.argv[1]); mode=sys.argv[2] if len(sys.argv)>2 else 'full'
COL=['fall_med','yrs_med','riv_med','rfall_med','ryrs_med','f95_med','fall_avg','yrs_avg','riv_avg','rfall_avg','ryrs_avg','f95_avg','ret_med','ret_avg','fall','yrs']; rows=[]
def add(pl,tag,v,**k): rows.append(dict(seed=seed,plan=pl,tag=tag)|dict(zip(COL,np.round(v,5)))|k)
rec=None
if mode=='redraw': X=RAW; g=np.random.default_rng(500+seed); n=len(X); i=(g.integers(0,n-90,n//91+1)[:,None]+np.arange(91)).ravel()[:n]; rec=X.iloc[i].set_axis(X.index)
elif mode!='full': raise SystemExit
BOTH=100*(np.exp(np.log(1.02)+(np.log(1.10)-np.log(1.02))/(np.log(1.14)-np.log(1.02))*(np.log(1.06)-np.log(1.02)))-1)/100
pls=[(.14,.06),(.10,.06)]+([(.10,BOTH)] if mode=='full' else []); h=Hist(pls,seed=seed,record=rec); DRAG=-(24+54+2*2.66+4)/100
for pl in pls:
    lab={(.14,.06):'14',(.10,.06):'10'}.get(pl,'10, both halves cut'); E=h.mint(pl); P=h.payers(E); add(lab,'MAIN' if mode=='full' else 'REDRAW',compare(E,P),**h.last,mswing=100*ysw(E),**{'sy_'+k:100*v for k,v in h.sy.items()},**h.info[pl])
    if lab.startswith('10,') or mode!='full': continue
    Q=h.payers(E,doubt=False,split=True); m=np.stack([month(E).ravel()]+[month(h.cache[k]).ravel() for k in('cat','pair','me')]+[month(Q).ravel()]); rows[-1].update(pswing=100*ysw(Q),real_mean=36500*float(Q.mean()),link_together=np.corrcoef(m)[0,4],**{'link_'+k:np.corrcoef(m)[0,i+1] for i,k in enumerate(('cat','pair','me'))},link_cat_me=np.corrcoef(m)[1,3]); h.cache.clear(); del Q
    for tag,d in(('order cost $10,000',DRAG),('order cost $50,000',DRAG/5),('d-.4',-.4),('d-.2',-.2),('d.2',.2),('d.4',.4),('d.6',.6),('d.9',.9),('d1.3',1.3)): add(lab,tag,compare(E,P,d=d/100),d=d)
    for c in(.5,.75,1.25,1.5,2.,3.): add(lab,f'size x{c}',compare(E,P,c=c))
    for tag,kw in {'without disaster bonds':dict(use=('pair','me')),'without pair':dict(use=('cat','me')),'without month end':dict(use=('cat','pair')),'only month end':dict(use=('me',)),'only disaster bonds':dict(use=('cat',)),'only pair':dict(use=('pair',)),'disaster bonds 2.0':dict(plan=dict(cat=2.)),'month end .18':dict(plan=dict(me=100*.18*.049)),'payers pay nothing':dict(plan=dict(cat=0.,pair=0.,me=0.)),'link .3':dict(link=.3),'link .2':dict(link=.2),'link 0':dict(link=0.),'link with MINT 0':dict(lm=0.),'link with MINT -.15':dict(lm=-.15),'link with MINT -.3':dict(lm=-.3),'pair money always reserved':dict(reserve=True),'no shared day for payers':dict(day=False)}.items(): P1=h.payers(E,**kw); add(lab,tag,compare(E,P1),**h.last)
    for s in(.35,.60): P1=h.payers(E,size=s); add(lab,f'MINT {s:.2f}',compare(E,P1,size=s),**h.last)
    for tag,kw,kp in(('failures: old rule',dict(fail='old'),{}),('failures: light',dict(fail='light'),{}),('failures: heavy',dict(fail='heavy'),{}),('shared day 6% of MINT',dict(day=.06),{}),('shared day inside plan',dict(inside=True),dict(inside=True))): E1=h.mint(pl,**kw); P1=h.payers(E1,**kp); add(lab,tag,compare(E1,P1),**h.last)
    G,F,Y=ev(E,P,.5,0.,0.); add(lab,'MINT .50 alone',np.r_[[np.nan]*12,100*(np.exp(np.median(G))-1),100*(np.exp(G.mean())-1),100*np.median(F),100*Y.mean()])
pd.DataFrame(rows).to_csv(OUT+f'raw_{mode}_{seed}.csv',index=False); print(seed,mode,'%.0fs'%(time.time()-t0))
