"""two checks: real funding figures, and the squeeze with the loss held to what lies at the exchange"""
from why_adv import led,need
from adversary import *
f=pd.Series(REAL.fund,RD[:len(REAL.fund)]); print(100*f.groupby(f.index.year).agg(['mean','min','max',lambda z:z.rolling(30).mean().min(),lambda z:(z<0).mean()]).round(3)); print('days below 0 since 2020',(f['2020':]<0).mean(),'longest run of 7-day mean below 0:'); g=(f['2020':].rolling(7).mean()<0).astype(int); print(g.groupby((g==0).cumsum()).sum().max())
W='a09 squeeze closes the short, then falls back'; R=[]; odd=[]
for h in range(160):
    M,x=make(W,h); c={}; o={}
    for n,s in(('X0',dict(G=0.)),('X1',{}),('D2',CYC3['D2'])):
        r=account(M,x,s,c)[0].copy(); kk={k:v for k,v in s.items() if k in('G','looks','NS')}; I=inp(M,x,c,**kk); L=ledger(M,I,None,crashrest(M.kd,5) if 'rest' in s else np.full(DT,.1),1,**(dict(k=1.,coins=.375,crash=.1,mult=1.)|x['ev'])); cl=np.flatnonzero(np.diff(L[:,CX])>0); cl=cl[cl>=S0]; o[n]=len(cl)>0; a=fall(r[S0:]); ra=cagr(r[S0:])
        for d in cl:
            E=L[d,CI]; b=-(max(L[d,5]+min(L[d,4],0),0))/E; hi=M.H[24*d:24*d+24].max()/M.p[24*d]
            if hi<1.5: odd.append((h,n,d,round(float(L[d,7]/E),2),round(float(M.L[24*d:24*d+24].min()/M.p[24*d]),2),round(float(r[d]),3)))
            r[d]=max(r[d],b)
        o[n+' fall']=a; o[n+' fall capped']=fall(r[S0:]); o[n+' ret']=ra; o[n+' ret capped']=cagr(r[S0:])
    R.append(o)
R=pd.DataFrame(R); print(R.mean(numeric_only=False).astype(float).round(2).to_string()); print('medians'); print(R[[c for c in R if 'fall' in c]].median().round(1).to_string()); print('worst'); print(R[[c for c in R if 'fall' in c]].max().round(1).to_string()); z=R[R['D2']&R['X1']&R['X0']]; print('all three closed',len(z)); print(z.mean().round(2).to_string()); print('odd',odd[:12],len(odd))
