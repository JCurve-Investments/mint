"""Strict money rule: open positions plus resting orders never above the cap. Slots go to the live orders nearest to their price (or to the most traded coins)."""
from port import *
import heapq
def book(r,exitms,w,cap=.10,key='near'):
    """r sorted by ts; returns mask of fills we would have had"""
    o=np.lexsort((r[key].values,r.ts.values));op=[];E=0.;keep=np.zeros(len(r),bool);ts=r.ts.values;kk=r[key].values;pend=[];last=None;s0=0
    for i in o:
        t=ts[i]
        if t!=last:
            for x in pend: heapq.heappush(op,x);E+=w
            pend=[]
            while op and op[0]<=t-60000: heapq.heappop(op);E-=w      # money of an exit is free one minute later
            last=t;s0=int(np.floor((cap-E)/w+1e-6))
        if kk[i]<=s0: keep[i]=True;pend.append(exitms[i])
    return keep
def prep(k,dep=.08):
    r=pd.read_parquet(R3+f'cap_{k}_{dep:.2f}.parquet');p=L(k,dep)[['sym','ts','cp','op','brp','bp','x','t','d','own60','age','br','vol']];r=r.merge(p,on=['sym','ts']);return r
if __name__=='__main__':
    for k in sys.argv[1]:
        r=prep(k);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=cost(r,k)
        for n,kw in(('half',{}),('full',dict(frac=1.))):
            J,px=exit_rule(cp,op,brp,ref,**kw);y=np.asarray(px-c);ex=r.ts.values+J*60000
            for key in('near','nears','neard','fall15','fall60','rank'):
                for w in(.001,.002,.005,.01):
                    z=book(r,ex,w,key=key);x=ser(r.ts[z],w*y[z]);q=st(x);h=[st(x,a,b)['pts'] for a,b in(('2018','2020-12-31'),('2021','2022-12-31'),('2023','2025-06-30'))];show(f'{k} {n} {key} {100*w:.1f}% fills {z.sum()} net {100*y[z].mean():.2f} parts '+'/'.join(f'{v:.1f}' for v in h),q)
