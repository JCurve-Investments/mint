"""The used-up past to June 2025, 3% funding: every candidate in every version, against the whole version and against Bitcoin alone made smaller to the same swing (never a loan beyond T-bills+1.5%).
python3 -B past3.py -> out/past.csv (two starts, 91-day block errors) and out/starts.csv (every start month)"""
from rules2 import *; import run
calendar(RD); run.DT=len(RD); X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None); KB=np.round(np.arange(.3,1.51,.05),2); out=[]; st=[]
def eqs(x,y,c):                                                     # x made as wild as y, less y
    q=(y-c).std(-1)/np.maximum((x-c).std(-1),1e-12); q=q[...,None] if np.ndim(q) else q; return cagr(c+q*(x-c)-np.maximum(q-1,0)*.015/365)-cagr(y)
M=REAL; P=M.p[::24]; END_=RD<=pd.Timestamp('2025-06-26')
for v in '2346':
    c={}; Q={k:one3(M,X0,v,s,c) for k,s in ({'base':{}}|CAND).items() if not(v=='2' and k in('B3','B4'))}; R={k:one3(M,X0,v,dict(kb=k),c)[0] for k in KB}; ep=tops_=None
    r=P[1:]/P[:-1]-1; w=Q['base'][1]; g=50*w*r; d=np.diff(np.r_[0,(w>0).astype(int),0]); ep=[(a,b,g[a:b].sum()) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1))]
    for s0 in pd.date_range('2015-10-01','2022-01-01',freq='MS'):
        on=(RD>=s0)&END_; i0=np.flatnonzero(on)[0]; c_=M.ir[on]; y=Q['base'][0][on]; two=str(s0)[:10] in('2015-10-01','2020-01-01'); sw=np.array([(R[k][on]-c_).std() for k in KB]); E=sorted([e for e in ep if e[0]>=i0],key=lambda e:-e[2]); top=E[:max(len(E)//10,1)]
        for k,(x_,h) in Q.items():
            if k=='base' and not two: continue
            x=x_[on]; kb=np.interp((x-c_).std(),sw,KB); j=min(np.searchsorted(KB,kb),len(KB)-1); a=KB[max(j-1,0)]; b=KB[j]; t=(kb-a)/(b-a) if b>a else 0.; z=(1-t)*R[a][on]+t*R[b][on]          # Bitcoin alone made smaller, same swing
            u=(x-c_).std()/(y-c_).std(); q=scaled(y,c_,u); row=dict(ver=v,start=str(s0)[:7],name=k,ret=cagr(x),fall=fall(x),less_size=cagr(x)-cagr(q),fall_size=fall(q),less_btc=cagr(x)-cagr(z),fall_btc=fall(z),kb=kb); st.append(row)
            if two: ix=eng.cb(on.sum(),1000,seed=11); g2=50*h*r; out.append(row|dict(err_size=(cagr(x[ix])-cagr(scaled(y,c_,u)[ix])).std(),err_btc=(cagr(x[ix])-cagr(z[ix])).std(),kept=100*sum(g2[e[0]:e[1]].sum() for e in top)/sum(e[2] for e in top)))
pd.set_option('display.width',230,'display.max_columns',40,'display.max_rows',500); O=pd.DataFrame(out); S=pd.DataFrame(st); O.to_csv('out/past.csv',index=False,float_format='%.3f'); S.to_csv('out/starts.csv',index=False,float_format='%.3f')
print(O.round(2).to_string()); S=S[S.name!='base']; S['a']=S.less_btc>0; S['b']=S.fall<S.fall_btc; S['c']=S.less_size>0; S['d']=S.fall<S.fall_size
print('share of 76 start months: more return than less Bitcoin; smaller fall; than smaller size; smaller fall; middle gains'); print(S.groupby(['ver','name']).agg(ret_btc=('a','mean'),fall_btc=('b','mean'),ret_size=('c','mean'),fall_size=('d','mean'),mid_btc=('less_btc','median'),mid_size=('less_size','median')).round(2).to_string())
