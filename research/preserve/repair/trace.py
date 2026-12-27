"""Hour-by-hour trace of the ruined histories in the engine as it was: what each reopening costs."""
from test_repair import *
def tracer():
    t=inspect.getsource(ENG_OLD._v2.py_func).replace('@njit(cache=True)\n','').replace('def _v2(','def TR(').replace('glow,a):','glow,a,aSd,crd):')
    for a,b in(('aS if live','aSd[d] if live'),('min(crash*E,','min(crd[d]*E,'),(' D+=q*(x-P)-.01*abs(q)*x; q=0.;'," LOG.append(('close',i,P,x,p[i+1],q,D,cx,ck,T+K,(hair*cx*x+D+q*(x-P))/(abs(q)*x),-q*(x-P),.01*abs(q)*x,E)); D+=q*(x-P)-.01*abs(q)*x; q=0.;"),
              ('                    t=D-Dt*E\n',"                    t=D-Dt*E; LOG.append(('cash',i,P,0,0,q,D,cx,ck,T+K,0,min(-t,max(T+K,0.)) if t<0 else -t,0,E))\n")): assert a in t,a; t=t.replace(a,b)
    g=dict(np=np,LOG=[]); exec(t,g); return g['TR'],g['LOG']
def run_(M,x,v,s):
    four(M,x,v,s,{}); (M,I,S,cr),k=CALL['a'][:4],CALL['k']; TR,LOG=tracer(); a=ENG_OLD.P0|{('S' if q=='coins' else q):z for q,z in k.items()}; n=len(I.pg)
    TR(M.p,M.H,M.L,I.wb,I.vb,I.wg,I.pg,I.ses,M.ir,M.fund,M.kd,M.km,M.sh,M.glow,tuple(float(a[x]) for x in ENG_OLD.KEYS),np.full(n+1,a['S']*a['k']),np.full(n+1,a['crash']) if cr is None else np.r_[cr,cr[-1]])
    return pd.DataFrame(LOG,columns='what hour price worst next short dollars cx ck cash cover gap_loss fee E'.split())
if __name__=='__main__':
    pd.set_option('display.width',220); pd.set_option('display.max_columns',30)
    for w,h,v,s in(('wide_range',2033,'6',F1|C2),('crash_and_failure',2047,'2',{})):
        M,x=exam.make(w,h); z=run_(M,x,v,s); q=z[z.what=='close']; i=q.index[0]; print('\n',w,h,'version',v,'shield' if s else '',x['ev']); y=z.iloc[max(i-1,0):i+9].copy(); u=y.price.iloc[-1]; print(y.round(4).to_string())
        print('closings',len(q),'first',q.hour.iloc[0],'last',q.hour.iloc[-1],'| shares of the account at the first closing: gap',round(q.gap_loss.sum()/q.E.iloc[0],3),'fee',round(q.fee.sum()/q.E.iloc[0],3),'| after the first one: gap',round(q.gap_loss[1:].sum()/q.E.iloc[0],3),'fee',round(q.fee[1:].sum()/q.E.iloc[0],3)); print(z[z.what=='cash'].round(4).iloc[-4:].to_string())
