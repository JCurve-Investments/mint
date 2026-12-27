from d import *
import exam
D=pd.read_pickle('/tmp/pg_revc_d_exam.pkl'); z=D[(D.cash<0)][['world','h','name','cash','fall','ret']]; print(z.groupby(['world','h']).size(),z[z.name.isin(['2','6','6 gold','6 shield'])].round(1).to_string())
for w,h in z.groupby(['world','h']).size().index[:2]:
    M,x=exam.make(w,h+2000); r,q=ex(M,x,{},'6',{}); L=LAST['L'][S0:]; c=100*((L[:,CQ]+np.minimum(L[:,CD],0))/L[:,CI]); i=c.argmin(); print(w,h,'day',i); print(pd.DataFrame(L[i-3:i+4],columns=eng.COL).round(3).to_string()); I=rules._in2(M,x,VER['6'],{}); print('gold weight',I.wg[S0+i-3:S0+i+4],'gold price',I.pg[S0+i-3:S0+i+4],'bad' ,None if x['bad'] is None else x['bad'].sum(),'days cash<0',(c<0).sum())
P=D[D.name.isin(['6','6 shield','6 F1'])].pivot(index=['world','h'],columns='name',values='cash'); print('histories with cash under 0:',(P<0).sum().to_dict(),'under 2%',(P<2).sum().to_dict(),'of',len(P))
