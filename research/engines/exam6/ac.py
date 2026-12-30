"""is any family predictable by short memory? correlation of returns at several lags, funding quantiles, stops"""
import sys; sys.path[:0]=['/home/user/exam6','/home/user/mint/research/engines']
import numpy as np,exam6,real; np.set_printoptions(suppress=True,linewidth=200)
def f(W):
    k=4 if W['asset']=='btc' else 1; x=np.diff(np.log(W['p'])); s=np.sqrt(exam6._ewn(x*x,.98)); z=np.clip(x[1:]/s[:-1],-4,4); c=lambda y:np.corrcoef(y[1:],y[:-1])[0,1]
    a=lambda n: c(z[:len(z)//(n*k)*n*k].reshape(-1,n*k).sum(1)); r1=W['p'][1:]/W['p'][:-1]
    return [c(z),a(1),a(5),a(20),a(60) if len(z)>240*k else 0,100*W['stop'].mean(),100*(W['hurt']>2).mean(),W['ir'].mean()*100]+list(np.percentile(W['fund'],[1,5,50,95,99])*100)
print('bar day 5d 20d 60d | stop% dear% bills | funding 1 5 50 95 99'); print('real_btc',np.round(f(real.btc()),2)); print('real_gold',np.round(f(real.gold()),2))
for w in exam6.WORLDS: print(w,np.round(np.mean([f(exam6.make(w,h)) for h in range(1000,1040)],0),2))
