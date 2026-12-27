"""Their engine, whole account. F1 cuts only Bitcoin; the unchanged rival is made smaller in Bitcoin AND gold. Second rival: only its Bitcoin half made smaller, gold left alone (q found for equal swing of the whole account, no loan)."""
import sys; sys.path.insert(0,'/home/user/mint/research/playground'); sys.path.insert(0,'/home/user/exam')
from train import *; import exam
n=int(sys.argv[1]); O=[]; J={'6':{},'F1':C_['F1'],'nob':dict(nob=True)}
def rivals(a,b,z,f):
    """a unchanged, b F1, z unchanged without Bitcoin, f T-bills; arrays"""
    sd=lambda y:(y-f).std(); s=sd(b)/sd(a); whole=f+s*(a-f); Q=np.linspace(.2,1.2,101); q=Q[np.argmin([abs(sd(z+q*(a-z))-sd(b)) for q in Q])]; part=z+q*(a-z); qf=Q[np.argmin([abs(np.median(fall(z+q*(a-z)))-np.median(fall(b))) for q in Q])]; return s,whole,q,part,z+qf*(a-z)
if __name__=='__main__':
    for bank,L,fam,mk in(('exam',list(exam.WORLDS),lambda w:exam.WORLDS[w]['family'],lambda w:(lambda h:exam.make(w,h))),('train',WORLDS,lambda w:FAM[w],lambda w:(lambda h:make(w,h)))):
        for w in L:
            R,F,_,_=study(mk(w),J,n); a,b,z=R[:,0],R[:,1],R[:,2]; s,wh,q,pa,pf=rivals(a,b,z,F); d=cagr(b)-cagr(pa); O.append(dict(bank=bank,family=fam(w),world=w,ret6=cagr(a).mean(),only_gold=cagr(z).mean(),F1=cagr(b).mean(),against_whole=(cagr(b)-cagr(wh)).mean(),against_btc_smaller=d.mean(),same_fall_btc=(cagr(b)-cagr(pf)).mean(),q=q,err=d.std()/n**.5))
    D=pd.DataFrame(O); D.to_csv('mix.csv',index=False,float_format='%.3f'); g=D.groupby(['bank','family']); T=g.mean(numeric_only=True); T['worlderr']=g.against_btc_smaller.std()/2; T['worlderr_whole']=g.against_whole.std()/2; print(T.round(2).to_string())
    calendar(RD); run.DT=len(RD); M=NS(**vars(REAL)); M.fund=np.full_like(M.fund,.03); x=dict(mult=1.,late=0,bad=None,ev={},hurt=None); r={k:one2(M,x,'6',o,{})[0] for k,o in J.items()}
    for a0 in('2020-01-01','2015-10-01'):
        on=(RD>=pd.Timestamp(a0))&(RD<=pd.Timestamp('2025-06-26')); a,b,z,f=(y[on] for y in(r['6'],r['F1'],r['nob'],M.ir)); s,wh,q,pa,pf=rivals(a,b,z,f); ix=eng.cb(on.sum(),1000,seed=3); e=np.std([cagr(b[i])-cagr(rivals(a[i],b[i],z[i],f[i])[3]) for i in ix[:300]]); print(a0,'F1',round(cagr(b),2),round(float(fall(b)),2),'whole smaller',round(cagr(wh),2),round(float(fall(wh)),2),'Bitcoin smaller',q,round(cagr(pa),2),round(float(fall(pa)),2),'gain',round(cagr(b)-cagr(pa),2),'err',round(e,2),'same fall',round(cagr(b)-cagr(pf),2))
