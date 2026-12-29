"""python3 -B past4.py <set> : the used-up past. Each candidate against X0 and X1 made smaller to the same swing and to the same worst fall; six order-hour shifts; block errors"""
from rules4 import *; import copy
from fbank import sets
calendar(RD); run.DT=len(RD); X=dict(mult=1.,late=0,bad=None,ev={},hurt=None); P=REAL.p[::24]; m=P[1:]/P[:-1]-1
def world(s=0,fund=None):
    M=copy.copy(REAL)
    if s: M.p=np.r_[REAL.p[s:],np.full(s,REAL.p[-1])]; M.H=np.r_[REAL.H[s:],np.full(s,REAL.p[-1])]; M.L=np.r_[REAL.L[s:],np.full(s,REAL.p[-1])]
    if fund is not None: M.fund=np.broadcast_to(fund,M.fund.shape).astype(float).copy()
    return M
def win(a): return (RD>=a)&(RD<='2025-06-26')
def eq(x,y,c): u=(x-c).std()/(y-c).std(); return scaled(y,c,u),u
def same_fall(y,c,f):
    a,b=.02,3.
    for _ in range(40): k=(a+b)/2; a,b=(k,b) if fall(scaled(y,c,k))<f else (a,k)
    return cagr(scaled(y,c,k))
def table(N,M,years=('2015-10-01','2020-01-01'),err=True,cols=True):
    c={}; R={q:account(M,X,s,c) for q,s in N.items() if s is not None}; out=[]
    for a in years:
        on=win(a); ir=M.ir[on]; ix=eng.cb(on.sum(),1500,seed=5); y={b:R[b][0][on] for b in('X0','X1')}
        h=R['X0'][2]['hold']; g=100*h*m*on; d=np.diff(np.r_[0,(h>.001).astype(int),0]); E=sorted([(u,v,g[u:v].sum()) for u,v in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1))],key=lambda e:-e[2]); E=[e for e in E if e[2]>0][:10]; tb=sum(e[2] for e in E)
        for q,(r,l,e) in R.items():
            x=r[on]; t=tidy(x,l[on],ir,e); o=dict(start=a[:4],name=q)|{k:t[k] for k in('ret','fall','infall','wyear','lossy','sharpe','sortino','under','sw','cost','exch','use')}; o['top10kept']=100*sum((100*e['hold']*m)[u:v].sum() for u,v,_ in E)/tb
            for b in('X0','X1'):
                z,u=eq(x,y[b],ir); o['sw_'+b]=cagr(x)-cagr(z); o['fall_'+b]=cagr(x)-same_fall(y[b],ir,t['fall'])
                if err: o['err_'+b]=(cagr(x[ix])-cagr(z[ix])).std()
            out.append(o)
    return pd.DataFrame(out)
if __name__=='__main__':
    pd.set_option('display.width',260,'display.max_columns',60,'display.max_rows',500); N=sets(sys.argv[1]); N={k:v for k,v in N.items() if v is not None and not(k[2:3]=='k')}
    T=table(N,world()); T.to_csv(f'out/past_{sys.argv[1]}.csv',index=False,float_format='%.3f'); print(T.round(2).to_string(index=False))
    S=pd.concat([table(N,world(s),err=False).assign(shift=s) for s in range(6)]); S.to_csv(f'out/past_{sys.argv[1]}_hours.csv',index=False,float_format='%.3f'); print('mean of six order-hour shifts'); print(S.groupby(['start','name'],sort=False)[['ret','fall','infall','sw_X0','sw_X1','fall_X0','fall_X1']].agg(['mean','min','max']).round(2).to_string())
    f=rules.eng.world('real').fund if hasattr(rules.eng,'world') else None
    if f is not None: print('actual funding'); print(table(N,world(0,f),err=False)[['start','name','ret','fall','sw_X0','sw_X1','fall_X0','fall_X1']].round(2).to_string(index=False))
