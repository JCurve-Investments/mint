"""Author's daily files, my test code. REST dated when it is known; sorted differences."""
from lib import *
A='/home/user/mint/research/doors/coins/'
def G(f): x=pd.read_csv(A+f,index_col=0,parse_dates=True);return lambda n,a=('1-2','2-3','3-5','5+'):x[[f'{n}_{q}' for q in a]].sum(axis=1)
g=G('flows.csv');h=G('flows2.csv');LD=('3-5','5+')
S,H,R=[W(g(k)) for k in('S','H','rest')];PP,Q,I=[W(h(k)) for k in('P','Q','I')];SL=W(g('S',LD))
Rk=W(g('rest').shift(7))
def go(t,c,p,nm,comb=None,wins=('13-18','19-25','all')):
    for w in wins:
        d=prep(c,5,w);e,a,b,n=link(d,list(c),p,comb=comb,nb=1200);print(t,w,n,' | '.join(f'{k} {x:+.3f} ({y:.3f}/{z:.3f})' for k,x,y,z in zip(nm,e,a,b)))
go('first design as run',dict(S=S,H=H,R=R),[(0,[1,2]),(1,[0]),(2,[]),(2,[0,1])],['C1','C2','REST','REST|S,H'])
go('first design, REST when known (+7d)',dict(S=S,H=H,R=Rk),[(0,[1,2]),(2,[]),(2,[0,1])],['C1','REST','REST|S,H'])
go('C3',dict(SL=SL),[(0,[])],['C3'])
go('second design',dict(P=PP,Q=Q,I=I),[(0,[2,1]),(2,[0,1]),(0,[]),(1,[])],['C5','C6','P','Q','P-Q'],comb=[[0,0,1,-1]])
m=pd.read_csv('my_flows.csv',index_col=0,parse_dates=True);s=lambda k:m[[k+str(b) for b in range(3)]].sum(axis=1)
Z=pd.DataFrame({'myDEL':W(s('del')),'myMOV':W(s('mov')),'S':S,'P':PP,'H':H,'REST':R,'Q':Q})['2013':].dropna();print(Z.corr(method='spearman').round(2).to_string())
