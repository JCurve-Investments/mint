import sys; sys.argv=['d','4000']
from d import *
import d
def sc(r): return score(r)
for harsh in(0,1):
    for plan in(.14,.10):
        m,H=world(plan,harsh); rg=np.random.default_rng(9); nm=f"{'harsh' if harsh else 'plain'} {plan:.0%}"
        F1=rg.random((N,T))<.019/365; F2=rg.random((N,T))<.019/365
        loss={'one exchange, all lost':lambda s:-.5*s*F1,'one exchange, half lost':lambda s:-.25*s*F1,'two exchanges, half each':lambda s:-.25*s*F1-.25*s*F2,'fund-held':lambda s:0}
        B=sc(TB+m+loss['one exchange, all lost'](1.)); print(nm,'base all at one exchange: return %.2f fall %.1f losing %.1f 1-in-20 %.1f'%tuple(B),flush=True)
        for k in('one exchange, half lost','two exchanges, half each'):
            q=sc(TB+m+loss[k](1.)); print('   same size,',k,'return %.2f fall %.1f losing %.1f 1-in-20 %.1f'%tuple(q))
        q=sc(TB+m+loss['one exchange, half lost'](1.)); Bh=q
        for bn,BB in(('all lost',B),('half lost',Bh)):
            for c in(0,.5,1.,2.):
                f=lambda s:sc(TB+s*(m-c/36500)); s=solve(f,BB[0],0,.5,1.6); q=f(s); print('   base',bn,'| fund-held cost %.1f: size %.2f fall %+.1f%% losing %+.1f 1-in-20 %.1f (from %.1f)'%(c,s,(q[1]/BB[1]-1)*100,q[2]-BB[2],q[3],BB[3]),flush=True)
        # F
        rb=np.random.default_rng(10); day=np.arange(T); me=(day%30.4375)>=27.4375; k=me.sum()
        bo=np.zeros((N,T),np.float32); bo[:,me]=rb.choice(tl,(N,k))*(.049/sdy)+.31*.049/k*10
        pr=rb.normal(.0053/365,.005/365**.5,(N,T)).astype(np.float32); cr=np.full((N,T),(.003+.003)/365,np.float32); hit=rb.random((N,T))<1/3652; cr-=.03*hit
        for j in range(3): cr-=.02*(rb.random((N,T))<.019/365)
        def fm(s): idle=1-s*H-.06; wp=np.clip(idle,0,.25); return sc(TB+s*m+wp*pr+np.where(me,np.clip(idle-wp,0,.4),0)*bo+cr)
        f0=lambda s:sc(TB+s*m); s0=solve(f0,5.,1,.02,1.); a=f0(s0); s1=solve(fm,5.,1,.005,1.); b_=fm(s1); print('   F at 5%% fall: bills size %.2f return %.2f 1-in-20 %.1f | with frozen payers size %.2f fall %.1f return %.2f 1-in-20 %.1f losing %.1f against %.1f'%(s0,a[0],a[3],s1,b_[1],b_[0],b_[3],b_[2],a[2]),flush=True)
        del m,H,F1,F2,bo,pr,cr
