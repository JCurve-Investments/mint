"""usage: test.py dev|exam"""
import sys; sys.path.insert(0,'/home/user/mint/research/barrier/info')
from lib import *
mode=sys.argv[1]; F=pd.read_csv('flows.csv',parse_dates=['d']).set_index('d'); O='/tmp/binfo/obm/'
p=pd.read_csv(O+'price.csv',parse_dates=['time']).set_index('time').PriceUSD['2011':'2025-06-30']; sp=pd.read_csv(O+'supply_btc.csv',parse_dates=['date']).set_index('date').value.replace(0,np.nan)
def W(x,k=7,lag=1): w=np.log((x.rolling(k).sum()+1)/sp); w=(w-w.rolling(365).mean())/w.rolling(365).std(); return w.clip(-3,3).reindex(p.index).shift(lag)
g=lambda n,a=('1-2','2-3','3-5','5+'):F[[f'{n}_{x}' for x in a]].sum(axis=1); LD=('3-5','5+')
S,H,R,SE,T=[W(g(n)) for n in('S','H','rest','self','tot')]; Yg=W(F.young); SL,HL,TL=[W(g(n,LD)) for n in('S','H','tot')]
r=np.log(p).diff().to_frame('B'); Y,_=fwd(r,(1,5,20)); c=r.B.cumsum(); m=lambda k:c-c.shift(k)
cut=lambda s:(s['2013':'2018'] if mode=='dev' else s['2019':]); f=lambda s:cut(pd.Series(np.asarray(s).ravel(),p.index)).values[:,None]; kw=dict(lo=60)
def L(n,x,ctl,k=5): led(mode,n+f' > {k}',plink(f(x),f(Y[k]),[f(q) for q in ctl],**kw))
if __name__=='__main__':
    b=[m(30),Yg]; L('T5 form on these data, total',T,b); L('C1 MAIN S after H, REST',S,b+[H,R]); L('C2 MAIN H after S',H,b+[S]); L('C3 MAIN long-dormant S (3y+)',SL,b)
    print('shown'); L('S alone',S,b); L('H alone',H,b); L('REST alone',R,b); L('self alone',SE,b); L('REST after S,H',R,b+[S,H]); L('long-dormant H',HL,b); L('long-dormant total',TL,b)
    for k in(1,20): L('S',S,b,k); L('H',H,b,k); L('long-dormant S',SL,b,k)
    for a in('1-2','2-3','3-5','5+'): L(f'S age {a}',W(g('S',(a,))),b); L(f'total age {a}',W(g('tot',(a,))),b)
    M=[m(5),m(20),m(60),m(120)]; L('S after more moves',S,b+M); L('S two more days late',S.shift(2),b); L('S share of S+H+REST (log ratio)',W(g('S')/(g('tot')+1)*sp),b)
    print('links',pd.concat([S,H,R,T],axis=1).pipe(cut).corr(method='spearman').round(2).values.tolist())
