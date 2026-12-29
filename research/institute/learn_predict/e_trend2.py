"""Bitcoin's own part: what is left beyond the size E1 already takes, and its money"""
from e_trend import *
P_=pickle.load(open('/tmp/lpwork/pred.pkl','rb')); PN=pickle.load(open('/tmp/lpwork/pred_ns.pkl','rb')); M=world(); r0,l,e,c=base(M); w0=c[kb()][0]; P=pd.Series(M.p[::24][1:],RD); X,Y,ok=feats(P.values); hold=w0.reshape(-1,4)[:,3][:len(RD)]; out=[]
for nm,Q in(('all markets',P_),('no shares',PN)):
    for h,H in enumerate((5,20)):
        for lab,p in(('own part',Q['Bitcoin'][2][:,h]),('pool, bad',-Q['Bitcoin'][0][:,h,1])):
            i=ok&np.isfinite(p)&np.isfinite(Y[:,h])&(RD>='2016-01-01'); A=np.c_[np.ones(i.sum()),hold[i],X[i,2]]; res=lambda v:v-A@np.linalg.lstsq(A,v,rcond=None)[0]; print(nm,H,lab,'plain %.3f (%.3f)'%bl(p[i],Y[i,h]),'beyond size and strength %.3f (%.3f)'%bl(res(p[i]),res(Y[i,h])))
            q=pd.Series(p,RD); q[~ok]=np.nan; z=(q-q.expanding(60).mean())/q.expanding(60).std(); f=np.clip(1+.25*z.fillna(0),.5,1.5).values; f=np.r_[1,f[:-1]]; out+=judge(with_btc(M,c,np.minimum(w0*np.repeat(f,4)[:len(w0)],.85))[0],r0,M.ir,f'{nm} {lab} {H}')
O=pd.DataFrame(out); print(O.round(2).to_string()); O.round(3).to_csv('out/trend_money_own.csv',index=False)
