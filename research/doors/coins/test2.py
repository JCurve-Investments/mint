"""usage: test.py dev|exam"""
import sys; sys.path.insert(0,'/home/user/mint/research/barrier/info')
from lib import *
mode=sys.argv[1]; F=pd.read_csv('flows2.csv',parse_dates=['d']).set_index('d'); O='/tmp/binfo/obm/'
p=pd.read_csv(O+'price.csv',parse_dates=['time']).set_index('time').PriceUSD['2011':'2025-06-30']; sp=pd.read_csv(O+'supply_btc.csv',parse_dates=['date']).set_index('date').value.replace(0,np.nan)
def W(x,k=7,lag=1): w=np.log((x.rolling(k).sum()+1)/sp); w=(w-w.rolling(365).mean())/w.rolling(365).std(); return w.clip(-3,3).reindex(p.index).shift(lag)
g=lambda n,a=('1-2','2-3','3-5','5+'):F[[f'{n}_{x}' for x in a]].sum(axis=1); LD=('3-5','5+')
P,Q,I,SE,T=[W(g(n)) for n in('P','Q','I','self','tot')]; Yg=W(F.young); PL,QL,TL=[W(g(n,LD)) for n in('P','Q','tot')]
r=np.log(p).diff().to_frame('B'); Y,_=fwd(r,(1,5,20)); c=r.B.cumsum(); m=lambda k:c-c.shift(k)
cut=lambda s:(s['2013':'2018'] if mode=='dev' else s['2019':]); f=lambda s:cut(pd.Series(np.asarray(s).ravel(),p.index)).values[:,None]; kw=dict(lo=60)
def L(n,x,ctl,k=5): led(mode,n+f' > {k}',plink(f(x),f(Y[k]),[f(q) for q in ctl],**kw))
if __name__=='__main__':
    b=[m(30),Yg]; L('C5 MAIN P after I, Q',P,b+[I,Q]); L('C6 MAIN I after P, Q',I,b+[P,Q]); print('shown'); L('P alone',P,b); L('Q alone',Q,b); L('I alone',I,b); L('Q after P',Q,b+[P]); L('self',SE,b); L('P 3y+',PL,b); L('Q 3y+',QL,b); L('T5 after P',T,b+[P])
    V5=W(g('P',('5+',))); L('P 5y+',V5,b); L('Q 5y+',W(g('Q',('5+',))),b)
    for k in(1,20): L('P',P,b,k); L('Q',Q,b,k); L('P 3y+',PL,b,k)
    L('P raw, no controls',P,[]); L('P two more days late',P.shift(2),b)
