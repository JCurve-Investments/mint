from sim2A import *; import time; t0=time.time(); seed=int(sys.argv[1]); mode=sys.argv[2] if len(sys.argv)>2 else 'full'
COL=['fall_med','yrs_med','riv_med','rfall_med','ryrs_med','f95_med','fall_avg','yrs_avg','riv_avg','rfall_avg','ryrs_avg','f95_avg','ret_med','ret_avg','fall','yrs']; rows=[]
def add(pl,tag,v,**k): rows.append(dict(seed=seed,plan=pl,tag=tag)|dict(zip(COL,np.round(v,5)))|k)
rec=dates=None
if mode=='redraw': g=np.random.default_rng(500+seed); n=len(RAW); i=(g.integers(0,n-90,n//91+1)[:,None]+np.arange(91)).ravel()[:n]; rec=RAW.iloc[i].set_axis(RAW.index); dates=RAW.index[i]
BOTH=np.exp(np.log(1.02)+(np.log(1.10)-np.log(1.02))/(np.log(1.14)-np.log(1.02))*(np.log(1.06)-np.log(1.02)))-1
full=mode=='full'; pls=[(.14,.06),(.10,.06)]+([(.10,BOTH)] if full else []); h=H2(pls,seed=seed,record=rec,dates=dates); DR=-(24+54+2*2.66)/100
for pl in pls:
    lab={(.14,.06):'14',(.10,.06):'10'}.get(pl,'10, both halves cut'); E=h.mint(pl); P=h.mix(E); add(lab,'MAIN' if full else 'REDRAW',compare(E,P),**h.last,mswing=100*ysw(E),linked=h.linked,**{'sy_'+k:100*v for k,v in h.sy.items()},**h.info[pl])
    if not full or lab.startswith('10,'): continue
    C=h.crash(doubt=False); S=h.mix(E,doubt=False); S2=h.mix(E,use=('pair','me'),doubt=False); c=lambda a:np.corrcoef(month(a).ravel(),month(E).ravel())[0,1]
    rows[-1].update(pswing=100*ysw(S),crash_swing=100*ysw(C),two_swing=100*ysw(S2),real_mean=36500*float(S.mean()),crash_mean=36500*float(C.mean()),link_crash=c(C),link_crash_shape=c(h.C),link_two=c(S2),link_all=c(S)); del C,S,S2
    for tag,d in(('j order cost $10,000',DR),('j order cost $50,000',DR/5),('d-.7',-.7),('d-.45',-.45),('d-.2',-.2),('d.2',.2),('d.5',.5)): add(lab,tag,compare(E,P,d=d/100),d=d)
    K={'without crash orders':dict(use=('pair','me')),'without pair':dict(use=('me','crash')),'without month end':dict(use=('pair','crash')),'only crash orders':dict(use=('crash',)),'crash orders at 0':dict(ck=dict(net=0.)),'crash orders 1.0 for 10%':dict(ck=dict(net=.6)),'month end .18':dict(plan=dict(me=100*.18*.049)),'month end .26':dict(plan=dict(me=100*.26*.049)),'month end 0':dict(plan=dict(me=0.)),'link .3':dict(link=.3),'link .2':dict(link=.2),'link .4':dict(link=.4),'payers pay nothing':dict(plan=dict(pair=0.,me=0.),ck=dict(net=0.)),
     'a crash loss on top':dict(ck=dict(inside=False)),'b all crash dollars lost, inside':dict(ck=dict(loss=.06)),'c once in five years, extra on top':dict(ck=dict(twice=True)),'d also on extra 35% crashes':dict(ck=dict(with35=True)),'e one dollar token':dict(ck=dict(token=True)),'f crash failures twice':dict(ck=dict(fails=2)),'g crash plan .06':dict(ck=dict(net=.06)),'m mean lowered by constant':dict(ck=dict(const=True)),'a+e+failures, crash plan honest':dict(ck=dict(inside=False,token=True))}
    for tag,kw in K.items(): add(lab,tag,compare(E,h.mix(E,**kw)),**h.last)
    Q=h.mix(E); l=(h.last['dayloss']/100)/2; Q[h.J[:,0],h.J[:,1]]-=np.float32(l); add(lab,'l shared day half a swing',compare(E,Q)); del Q
    for s in(.35,.60): add(lab,f'MINT {s:.2f}',compare(E,h.mix(E,size=s),size=s),**h.last)
    for tag,kw in(('failures: old rule',dict(fail='old')),('failures: light',dict(fail='light')),('shared day 6% of MINT',dict(day=.06))): E1=h.mint(pl,**kw); add(lab,tag,compare(E1,h.mix(E1)))
    G,F,Y=ev(E,P,.5,0.,0.); add(lab,'MINT .50 alone',np.r_[[np.nan]*12,100*(np.exp(np.median(G))-1),100*(np.exp(G.mean())-1),100*np.median(F),100*Y.mean()])
pd.DataFrame(rows).to_csv(OUT2+f'raw_{mode}_{seed}.csv',index=False); print(seed,mode,'%.0fs'%(time.time()-t0),flush=True)
