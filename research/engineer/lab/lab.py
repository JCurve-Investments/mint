"""Stress laboratory: python3 -B lab.py <world|all|table> <n> [seed].  Re-runs the finished rules of the candidates on made-up histories. Paper research.
Daily returns of the counted 1,092 days go to /tmp/eng_lab; `table` writes out/lab.csv from them."""
from gen import *
HERE=os.path.dirname(os.path.abspath(__file__)); TMP='/tmp/eng_lab/'; os.makedirs(TMP,exist_ok=True); os.makedirs(HERE+'/out',exist_ok=True)
def calendar(days):
    for m in(eng,cand): m.DAYS=days; m.ND=len(days); m.D0=days[0]
NAMES={'1':'1 MINT original','2':'2 MINT refined','3':'3 CORE refined','4':'4 GROWTH refined','5':'5 Full trend + crash','6':'6 the same, corrected brake'}
V2={'2':('m',dict(crash=0)),'4':('l',dict(k=.9)),'5':('l',{}),'6':('e',{}),'L':('l',dict(crash=0))}
# structural repairs (existing parts only); filled in the cycles, see REPORT.md
def _patched():
    """repair A: eng._v2 with one rule changed: after a forced closing the short is reopened only when the refill has arrived"""
    import inspect; t=inspect.getsource(eng._v2.py_func).replace('@njit(cache=True)\n','').replace('def _v2','def _v2r')
    for a,b in((' closed=True; fix=i+1',' closed=True; due=i+int(delay); fix=due+1; nope=fix; wait=True'),('if live and (h%6==0 or i==fix):','if live and (h%6==0 or i==fix) and i>=nope:'),('dlow=1.; sc=0.; E0=1.','dlow=1.; sc=0.; E0=1.; nope=-1')): assert t.count(a)==1,a; t=t.replace(a,b)
    d=dict(np=np); exec(t,d); return njit(d['_v2r'])
_v2r=_patched()
REP={'5b':('l',dict(S=.30)),'2A':('m',dict(crash=0,fn=_v2r)),'6A':('e',dict(fn=_v2r)),'6B':('e',dict(S=.30,fn=_v2r)),'6C':('e',dict(S=.30,crash=.05,fn=_v2r)),'E':('e',dict(crash=0))}
SIX=list('123456'); ORDER=SIX+['L']+list(REP)
_ny0=eng.ny; LATE=dict(on=None)
def ny(M):
    d,f,l=_ny0(M)
    if LATE['on'] is not None:
        x=pd.Series(M.p,pd.date_range(eng.D0,periods=len(M.p),freq='h',tz='UTC')).tz_convert('America/New_York').tz_localize(None); x=x[x.index.hour==22]; x=x.set_axis(x.index.normalize()); x=x[~x.index.duplicated()].reindex(eng.DAYS).ffill().bfill().values; f=np.where(LATE['on'],x,f)
    return d,f,l
eng.ny=ny
def allinputs(M): return dict(m=eng.inputs(M),l=eng.inputs(M,True),e=eng.inputs(M,True,True))
def candidates(M,x=None,only=None,keep=False):
    """name -> NS(r daily returns, cash lowest share per day, closed). x: extra settings of the world"""
    x=x or dict(mult=1.,late=0,bad=None,ev={},hurt=None); I=allinputs(M); nd=eng.ND; mult=x['mult']; ev=x['ev']; bad=np.ones(nd,bool) if x['late'] else x['bad']; LATE['on']=bad; O={}
    if bad is not None:
        for i in I.values():
            w=i.wb.copy(); b4=np.repeat(bad,4); w[1:]=np.where(b4[1:],i.wb[:-1],i.wb[1:]); i.wb=w; g=i.wg; s=np.flatnonzero(i.ses); y=g[s].copy(); y[1:]=np.where(bad[s][1:],g[s][:-1],g[s][1:]); z=pd.Series(np.nan,range(nd)); z[s]=y; i.wg=z.ffill().fillna(0).values
    want=lambda n: only is None or n in only; hurt=x['hurt']; e0=int(ev.get('ev',-1))
    if want('1'):
        r=eng.record(M,I['m'],mult)[0].values.copy()
        if hurt is not None: r-=(hurt-1)*(r-eng.record(M,I['m'],2.)[0].values)
        if e0>=0: r[e0//24]=(1+r[e0//24])*.5-1
        G=np.r_[0,I['m'].wg[:-1]]*.5; O['1']=NS(r=r,cash=.5-G,closed=0,net=.5*I['m'].wb[::4],gold=G)
    if want('3'):
        c=eng.fundtrend(M,I['l'],mult=mult); r=c.r
        if hurt is not None: r=r-(hurt-1)*(r-eng.fundtrend(M,I['l'],mult=2.).r)
        kd=.1*M.kd
        if e0>=0: kd=kd.copy(); kd[e0//24]-=.1*float(ev['evK'])
        O['3']=NS(r=.6*r+.2*M.res+.1*M.ir+kd,cash=.6*(1-c.W-c.G)+.1,closed=0,net=.6*c.W,gold=.6*c.G)
    for n,(b,k) in (V2|REP).items():
        if not want(n): continue
        k=dict(k); fn=k.pop('fn',None); old=eng._v2; eng._v2=fn or old
        try: R=eng.v2(M,I[b],**(k|ev|dict(mult=mult)))
        finally: eng._v2=old
        E=R.E.values; r=E[1:]/E[:-1]-1
        if hurt is not None: r=r-(hurt-1)*np.diff(R.cost.values)/E[:-1]
        cl=R.closed.values; O[n]=NS(r=r,cash=((R['T']+np.minimum(R.D,0))/R.E).values[1:],closed=cl,net=((R.cx+R.ck+R.q)/R.E).values[:-1],gold=(R.G/R.E).values[:-1])
        if keep: O[n].R=R
    LATE['on']=None; return O
def hold(M,s0):
    """half Bitcoin, half gold fund, bought once"""
    d=eng.DAYS; b=M.p[24*s0::24]; b=b[1:]/b[0]; g=M.g.reindex(pd.date_range(M.g.index[0],d[-1])).ffill().reindex(d).values; k=np.arange(1,len(b)+1); g=g[s0:]/g[s0-1]; v=.5*b*np.exp(-.0025/365*k)+.5*g*np.exp(-.001/365*k); return np.r_[v[0]*(1-.0005),v[1:]/v[:-1]]-1
def one(w,gen,h,seed=1,only=None,keep=False):
    o,x=make(w,gen,h,seed); M=finish(o,x); return candidates(M,x,only,keep),M,x
def simulate(w,gen,n,seed=1,names=None,tag=''):
    names=names or ORDER; R=np.empty((n,len(names),N3),'f4'); C=np.empty((n,len(names))); K=np.zeros((n,len(names))); H=np.empty((n,N3),'f4'); F=np.empty((n,N3),'f4'); BT=np.empty(n)
    for h in range(n):
        O,M,x=one(w,gen,h,seed,names)
        for j,c in enumerate(names):
            q=O[c]; R[h,j]=q.r[S0:]; C[h,j]=100*np.min(q.cash[S0:]); K[h,j]=q.closed[-1]-q.closed[S0] if np.ndim(q.closed) else 0
        H[h]=hold(M,S0); F[h]=M.ir[S0:]; BT[h]=M.p[-1]/M.p[24*S0]
    np.savez(f'{TMP}{tag}{w}_{gen}.npz',R=R,C=C,K=K,H=H,F=F,B=BT,names=np.array(names)); return R
def cagr(x): return 100*np.expm1(np.log1p(np.asarray(x,'f8')).mean(-1)*365)
def fall(x): e=np.cumprod(1+np.asarray(x,'f8'),-1); return 100*np.max(1-e/np.maximum(np.maximum.accumulate(e,-1),1),-1)
def scaled(x,f,s): return f+s*(x-f)-max(s-1,0)*.015/365
def table(ws=None,tag='',path='/out/lab.csv'):
    rows=[]; ws=ws or WORLDS
    for gen in(1,2):
        usual={}
        for w in ['neutral']+[w for w in ws if w!='neutral']:
            f=f'{TMP}{tag}{w}_{gen}.npz'
            if not os.path.exists(f): continue
            Z=np.load(f); nm=list(Z['names']); R,F,H=Z['R'].astype('f8'),Z['F'].astype('f8'),Z['H'].astype('f8'); n=len(R); m=R[:,nm.index('2')]; sw=lambda y:(y-F).std(); se=lambda d:d.std(ddof=1)/n**.5
            for j,c in enumerate(nm):
                r=R[:,j]; s=sw(r)/sw(m); 
                if w=='neutral': usual[c]=s
                a=cagr(r); q=fall(r); y=scaled(m,F,s); ry=cagr(y); fy=fall(y); d=a-ry; u=a-cagr(scaled(m,F,usual.get(c,s))); sh=sw(r)/sw(H); z=scaled(H,F,sh); rz=cagr(z); fz=fall(z); mf=cagr(F)
                rows.append(dict(world=w,generator=gen,histories=n,candidate=c,bitcoin_end_median=np.median(Z['B']),swing=100*sw(r)*365**.5,return_median=np.median(a),return_1in10=np.quantile(a,.1),return_mean=a.mean(),fall_median=np.median(q),fall_1in10=np.quantile(q,.9),fall_worst=q.max(),chance_loss_3y=100*(a<0).mean(),chance_below_tbills=100*(a<mf).mean(),tbills=mf.mean(),short_closed_histories=int((Z['K'][:,j]>0).sum()),lowest_cash=Z['C'][:,j].min(),lowest_cash_median=np.median(Z['C'][:,j]),share_of_refined=s,rival_return_median=np.median(ry),rival_return_1in10=np.quantile(ry,.1),rival_fall_median=np.median(fy),less_rival=d.mean(),less_rival_err=se(d),less_rival_sd=d.std(),fall_less_rival=(q-fy).mean(),fall_less_rival_err=se(q-fy),less_usual_share=u.mean(),less_usual_share_err=se(u),hold_return_median=np.median(rz),hold_return_1in10=np.quantile(rz,.1),hold_fall_median=np.median(fz),less_hold=(a-rz).mean(),less_hold_err=se(a-rz)))
    D=pd.DataFrame(rows); D['world']=pd.Categorical(D.world,ws if 'neutral' in ws else ['neutral',*ws]); D=D.sort_values(['world','generator'],kind='stable')
    if path: D.to_csv(HERE+path,index=False,float_format='%.3g')
    return D
calendar(CAL)
if __name__=='__main__':
    w=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 300; sd=int(sys.argv[3]) if len(sys.argv)>3 else 1
    if w!='table':
        for v in(WORLDS if w=='all' else [w]):
            for g in(1,2): simulate(v,g,n,sd); print(v,g,flush=True)
    pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',500); D=table(WORLDS if w in('all','table') else [w],path='/out/lab.csv' if w in('all','table') else None)
    print(D[['world','generator','candidate','swing','return_median','return_1in10','fall_median','fall_1in10','chance_loss_3y','short_closed_histories','lowest_cash','less_rival','less_rival_err','less_hold']].round(1).to_string(index=False))
