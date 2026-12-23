import sys,os,json,math,time,csv
os.chdir('/home/user/wt-evowtm'); sys.path.insert(0,'research/hybrid/engine')
import numpy as np, hybrid as HY, sim, u3, phase2
a=sys.argv[1]; V={'btc':'HYBF','gold':'REGIME'}[a]; t0=time.time()
D=sim.Data(a,start=u3.START[a]); L=D.cfg['lag']; idx=np.flatnonzero(D.decide)
F,hvol=HY.features(D); Ff,_=HY.features(D,frozen_components=True)
def pos_fixed(D,S,hvol,gate):
    r=D.ret_exec.copy(); src=open(HY.__file__).read()
    s=src[src.index('def positions('):src.index('def champion_challenger')]
    old="""        if i:
            eq *= 1 + w[i - 1] * np.nan_to_num(D.ret_exec[i - 1])
"""
    new="""        if D.decide[i] and ORD[i] - 1 - LAG >= 0:
            j_ = IDX[ORD[i] - 1 - LAG]; eq *= 1 + w[j_] * np.nan_to_num(D.ret_exec[j_])
"""
    assert old in s; ns=dict(vars(HY)); ord_=np.full(len(D.days),-1); ord_[idx]=np.arange(len(idx)); ns.update(ORD=ord_,IDX=idx,LAG=L)
    exec(s.replace(old,new),ns); return ns['positions'](D,S,hvol,gate=gate)
def lagfund(F):
    G=dict(F); g,v=F['q_funding7']; v=np.r_[np.nan,v[:-1]]; G['q_funding7']=(g,v)
    G['i_release_x_pos']=('inter',F['e_release7'][1]*np.nan_to_num(HY._z_roll(v,365))); return G
def walkV(FF,fixprior=False):
    if a=='btc': return HY.walk(D,FF,list(FF),'frozen')
    if not fixprior: return HY.walk(D,FF,list(FF),'regime')
    s=open(HY.__file__).read(); s=s[s.index('def walk('):s.index('# ---------------------------------------------------------------- decision')]
    old='Q = fit_stack(X, z, up, rr, prior=np.r_[P["w"][0], P["w"][1:] * P["sd"] / P["sd"]])'
    new='''m_, s_ = np.nanmean(X[rr], 0), np.nanstd(X[rr], 0); s_[~np.isfinite(s_) | (s_ == 0)] = 1.0; m_[~np.isfinite(m_)] = 0.0
                            Q = fit_stack(X, z, up, rr, prior=np.r_[P["w"][0] + P["w"][1:] @ ((m_ - P["mu"]) / P["sd"]), P["w"][1:] * s_ / P["sd"]])'''
    assert old in s; ns=dict(vars(HY)); exec(s.replace(old,new),ns); return ns['walk'](D,FF,list(FF),'regime')
mask=u3.dev_mask(D); i0,i1=phase2.window(D)
qnt=u3.base_signal(D)*np.nan_to_num(sim.vol_scale(D,HY.TARGET[a])); rq=sim.run(D,qnt,band=.1)
def rep(name,S,fix=False,g=None):
    g=HY.skill_gate(D,S) if g is None else g
    w,mr=(pos_fixed(D,S,hvol,g) if fix else HY.positions(D,S,hvol,gate=g)); r=sim.run(D,w,band=.1); m=sim.metrics(D,r)
    pb=u3.paired_boot((r['net']-rq['net'])[i0:i1]*365,20261221)
    ds=HY.direction_stats(D,S['p_up'],mask)
    print(a,name,dict(cagr=m['cagr_pct'],sharpe=m['sharpe'],dd=m['maxdd_pct'],gate=round(100*g[mask&D.decide].mean(),1),vsQNT=pb,dir=(ds['hit_pct'],ds['brier'])),round(time.time()-t0),flush=True); return w,g,S
FF=Ff if a=='btc' else F
S=walkV(FF); w,g,_=rep('as published',S)
J={r['date']:float(r['position']) for r in csv.DictReader(open(f'research/hybrid/engine/out/journal_{a}_{V}.csv'))}
print('reproduces journal: max |diff|',max(abs(w[i]-J[str(D.days[i])]) for i in idx if str(D.days[i]) in J))
wb,_,_=rep('brake clock fixed',S,fix=True); print(' days changed',int((np.abs(wb-w)>1e-9)[mask].sum()))
if a=='btc':
    S2=walkV(lagfund(FF)); w2,g2,_=rep('funding one day later',S2); print(' positions changed',int((np.abs(w2-w)>1e-9)[mask].sum()),'gate changed',int((g2!=g)[mask].sum()))
else:
    S2=walkV(FF,True); w2,g2,_=rep('regime prior fixed',S2); print(' positions changed',int((np.abs(w2-w)>1e-9)[mask].sum()),'gate changed',int((g2!=g)[mask].sum()))
# gate at the forward launch, using only development outcomes that matured by 2025-06-30 (no locked data)
z,f,sig,known=HY.targets(D); past=np.flatnonzero(np.isfinite(S['mu_z'])&np.isfinite(z))
rk=lambda x:np.argsort(np.argsort(x))
for step in (1,5):
    p=past[-250:][::-1][::step]; rho=np.corrcoef(rk(S['mu_z'][p]),rk(z[p]))[0,1]; print(' launch gate, matured dev rows only, every',step,'n',len(p),'rho',round(rho,3),'t',round(rho*math.sqrt(len(p)-1),2),'open if >1.645; last origin',D.days[past[-1]])
# regular gate thinned to every 5th prediction over history
