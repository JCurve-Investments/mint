"""python3 -B realism.py [n] : each mechanism in its neutral world against real Bitcoin"""
import sys; from bank import *; from gen import _day
def tab(n=200):
    R={}; p=RD.get_loc(pd.Timestamp('2015-10-01')); a=gen.a0; R['real15-19']=gen.stats(_day[p:a],hG[p:a],hS[p:a]); R['real20-25']=gen.stats(_day[a:],hG[a:],hS[a:])
    z=pd.DataFrame([gen.stats(_day[i:i+1092],hG[i:i+1092],hS[i:i+1092]) for i in range(p,len(_day)-1092,30)]); R['3y lo'],R['3y hi']=z.min(),z.max()
    for m in 'ABCD':
        q=[]
        for h in range(n):
            o,x=history('neutral',h,m); d=o.r[W0:].sum(1); s=gen.stats(d,o.g[W0:],o.ses[W0:]); u=o.r[W0:].ravel(); s|={'hour kurtosis':((u/u.std())**4).mean(),'crash income pts/yr':10*o.kd[W0:].sum()/3,'crash worst day pts':10*o.kd[W0:].min(),'crash days/yr':(o.km[W0:]<0).sum()/3,'funding mean %':100*x['fund'][S0:].mean(),'funding sd %':100*x['fund'][S0:].std()}; q.append(s)
        z=pd.DataFrame(q); R[m+' med']=z.median(); R[m+' 10']=z.quantile(.1); R[m+' 90']=z.quantile(.9); R[m+' mean']=z.mean()
    # own ladder on the real hours, for the level
    k,_=ladder(hR.ravel(),hH.ravel(),hL.ravel(),RUNG,RW,.0015,12,24); u=lambda v:((v/v.std())**4).mean()
    T=pd.DataFrame(R); T.loc['crash income pts/yr',['real15-19','real20-25']]=[10*k[p:a].sum()/((a-p)/365),10*k[a:].sum()/((len(k)-a)/365)]; T.loc['crash worst day pts',['real15-19','real20-25']]=[10*k[p:a].min(),10*k[a:].min()]; T.loc['hour kurtosis',['real15-19','real20-25']]=[u(hR[p:a].ravel()),u(hR[a:].ravel())]; return T
if __name__=='__main__': pd.set_option('display.width',280,'display.max_columns',40); T=tab(int(sys.argv[1]) if len(sys.argv)>1 else 200).round(2); print(T.to_string()); T.to_csv('/home/user/hidden_bank/realism.csv')
