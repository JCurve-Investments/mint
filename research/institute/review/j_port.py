"""portD without the look at the later three decisions of the same day; bank 5 worlds are spent, new histories not needed: 28 x 12, paired difference only. Then the past: only Bitcoin smaller against all smaller."""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/institute']
import rules5 as R5; from rules5 import *; import bank5,inspect
s=inspect.getsource(R5.overlay); a='H=wb.reshape(-1,4)[:n].mean(1)'; assert s.count(a)==1; ns=dict(vars(R5)); exec(s.replace(a,'H=np.r_[0.,wb.reshape(-1,4)[:n][:-1,3]]').replace('def overlay','def ov2'),ns); ov1,ov2=R5.overlay,ns['ov2']
if sys.argv[1]=='bank':
    W,mk=bank5.get('x5'); O=[]
    for w in W:
        for h in range(12):
            M,x=mk(w,h); o=[]
            for f in(ov1,ov2): R5.overlay=f; r=R5.acc5(M,x,dict(port=1,top=1.),{})[0][S0:]; e=r-M.ir[S0:]; o+=[cagr(r),fall(r),e.mean()/e.std()*365**.5]
            O.append((w,*o))
    D=pd.DataFrame(O,columns='w r1 f1 s1 r2 f2 s2'.split()); g=D.groupby('w').mean(); print(g.mean().round(3).to_dict(),'difference ratio',(g.s2-g.s1).mean().round(4),(g.s2-g.s1).sem().round(4))
else:
    sys.argv=['x']; import past4 as P4; X=P4.X; O=[]
    for s in range(6):
        M=P4.world(s); sh={}; 
        R={'E1':R5.acc5(M,X,{},sh)[0]}|{z:R5.acc5(M,X,dict(kb=z),sh)[0] for z in(.85,.7,.55)}
        for y in('2015-10-01','2020-01-01'):
            on=P4.win(y); ir=M.ir[on]; e=R['E1'][on]
            for z in(.85,.7,.55): x=R[z][on]; q,_=P4.eq(x,e,ir); O.append((y,z,cagr(x)-cagr(q),cagr(x)-P4.same_fall(e,ir,float(fall(x))),cagr(x),fall(x)))
    print(pd.DataFrame(O,columns='from kb eqswing samefall ret fall'.split()).groupby(['from','kb']).mean().round(2))
