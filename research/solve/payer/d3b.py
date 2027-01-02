"""D3 within the money, sensitivities, one storm, redrawn worlds, best size at 14%"""
from d3 import *
def capped(W,E,mu,cap,f,tg):
    w,_=weights4(E,mu); w=w/w[:2].sum()
    for _ in range(25):
        b,q=solve_k(E,w,tg,f,cap)
        if q.sum()<=1.0005 or w[3]<=0: break
        w[3]=max(w[3]-1.1*(q.sum()-1)/max(q[:2].sum(),.1),0)
    return b,q
def go(W,tag,E,mu,cap=.2,fixed=None,**k):
    for c,f in(('median',med),('mean',mlog)):
        tg=np.median(W.o[0]) if c=='median' else W.o[0].mean()
        if fixed is None: b,q=capped(W,E,mu,cap,f,tg); QQ[c]=q
        else:                                         # sizes of the plan kept; only what happens differs; same sizes of fused
            q=fixed[c]; b=sum(np.float32(a)*x for a,x in zip(q,E))
        o=outcome(T/365+b); r=dict(tag=tag,by=c,btc=q[0],gold=q[1],disaster=q[2],bonds=q[3],money=q.sum(),ret='%.1f>%.1f'%(100*(np.exp(np.median(W.o[0]))-1),100*(np.exp(np.median(o[0]))-1)),fall=100*(np.median(o[1])/np.median(W.o[1])-1),lose=100*(o[2].mean()-W.o[2].mean()),fall20=100*(np.quantile(o[1],.95)/np.quantile(W.o[1],.95)-1))|k; rows.append(r); print(' '.join(f'{a}={v:.3f}' if isinstance(v,(float,np.floating)) and a in('btc','gold','disaster','bonds','money') else f'{a}={v:.1f}' if isinstance(v,(float,np.floating)) else f'{a}={v}' for a,v in r.items()),flush=True)
rows=[]; QQ={}
if __name__=='__main__':
    for plan in(.10,.14):
        W=W3(plan); E0=W.H; m0=[float(x.mean()*365) for x in E0]; mu=lambda c=2.,b=.2: np.array(m0+[c/100,b*gs]); A,sc,_=cats(W.S,W.ev,W.S['f']); BD=W.bond(); no=np.random.default_rng(1).standard_normal(BD.shape,dtype=np.float32)*1e-4
        go(W,'D3 money 1',E0+[A+lev(2.),BD],mu(),plan=plan); Q={k:v.copy() for k,v in QQ.items()}
        go(W,'D3 listed fund 1.2',E0+[A+lev(1.2),BD],mu(1.2),plan=plan); go(W,'disaster at most 10%',E0+[A+lev(2.),BD],mu(),cap=.1,plan=plan); go(W,'disaster 1.2, no bonds',E0+[A+lev(1.2),no],mu(1.2,0),plan=plan)
        go(W,'plan sizes, disaster pays 0',E0+[A+lev(0),BD],None,fixed=Q,plan=plan); go(W,'plan sizes, both pay 0',E0+[A+lev(0),W.bond(0.)],None,fixed=Q,plan=plan)
        go(W,'bonds link .3',E0+[A+lev(2.),W.bond(link=.3)],mu(),plan=plan)
        for t,kw in dict(very_heavy_tail=dict(el=.03,lam=.4),panic_on_top=dict(ontop=True),storm40_year5=dict(force=.40)).items():
            A2,s2,_=cats(W.S,W.ev,W.S['f'],**kw); go(W,t+(' (sizes kept)' if 'storm' in t else ''),E0+[A2+lev(2.),BD],mu(),fixed=Q if 'storm' in t else None,plan=plan); del A2
        if plan==.14:
            best=[]
            for g_ in(.26,.30,.37):
                for c in(.05,.1,.15):
                    for b_ in(0,.1,.2,.3):
                        E4=E0+[A+lev(2.),BD]; tg=W.o[0].mean(); rest=g_*E0[1]+np.float32(c)*(A+lev(2.))+np.float32(b_)*BD; lo,hi=0.,.5
                        for _ in range(10): m=(lo+hi)/2; lo,hi=(m,hi) if mlog(T/365+m*E0[0]+rest)<tg else (lo,m)
                        o=outcome(T/365+m*E0[0]+rest); best.append((round(100*(np.median(o[1])/np.median(W.o[1])-1),1),round(100*(o[2].mean()-W.o[2].mean()),2),round(m,3),g_,c,b_))
            best.sort(key=lambda r:max(-r[0]*-1/10*-1,0) ); best.sort(key=lambda r:-min(-r[0]/10,-r[1]/3)); print('14% plan, best sizes of 36 (fall, lose, btc, gold, disaster, bonds):',best[:4],flush=True)
        del W,A,BD
    # redrawn worlds
    for plan in(.10,.14):
        for sd in(2,3,4): 
            W=W3(plan,sh_seed=20+sd,ev_seed=100+sd,mint_seed=sd); m0=[float(x.mean()*365) for x in W.H]; A,sc,_=cats(W.S,W.ev,W.S['f'],seed=50+sd); go(W,f'D3 redraw {sd}',W.H+[A+lev(2.),W.bond()],np.array(m0+[.02,.2*gs]),plan=plan); del W,A
        W=W3(plan,gold=.045); m0=[float(x.mean()*365) for x in W.H]; A,sc,_=cats(W.S,W.ev,W.S['f']); go(W,'gold planned 4.5%',W.H+[A+lev(2.),W.bond()],np.array(m0+[.02,.2*gs]),plan=plan); del W,A
    pd.DataFrame(rows).to_csv(HERE+'out_d3b.csv',index=False)
