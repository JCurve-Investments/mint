"""Topic 2: every rise of 10%+ in Bitcoin and gold since October 2015 and why MINT did not earn all of it. Description with hindsight."""
from com import *
def legs(p,up,down):
    """zigzag on closes: (low index, high index) of rises of at least `up`, ended by a fall of `down`"""
    L=[]; lo=hi=0; rising=False
    for i in range(1,len(p)):
        if not rising:
            if p[i]<p[lo]: lo=i
            elif p[i]>=p[lo]*(1+up): rising=True; hi=i
        else:
            if p[i]>p[hi]: hi=i
            elif p[i]<=p[hi]*(1-down): L.append((lo,hi)); rising=False; lo=i
    if rising: L.append((lo,hi))
    return L
CA=['late: signal still off','out early or thrown out','volatility size','brake','cap .85','band and waiting']
def chain(sg,sz,p,band=.2,cap=.85,low=None):
    """one book: holding, brake state and stage sizes at each decision"""
    n=len(p); w=np.zeros(n); br=np.zeros(n); eq=pk=1.; h=0.; was=False
    for i in range(n):
        if i: eq*=1+h*(p[i]/p[i-1]-1); pk=max(pk,eq)
        b=eq<.85*pk; br[i]=b; t=min(sg[i]*sz[i]*(.5 if (low is not None and low[i]) else 1)*(.5 if b else 1),cap) if sz[i]==sz[i] else 0.
        if abs(t-h)>band or (t==0 and h>0) or (low is not None and low[i]!=was and t!=h): h=t
        if low is not None: was=low[i]
        w[i]=h
    return w,br
def split(w,sg,sz,br,r,first,low=None):
    """w,sg,sz,br in force during each step, r the step's return; first = steps before the first purchase inside a leg. Points of a full holding."""
    sz=np.nan_to_num(sz); a=sg*1.; s1=a*sz; s2=s1*np.where(low,.5,1) if low is not None else s1; s3=s2*np.where(br>0,.5,1); s4=np.minimum(s3,.85); X=np.zeros((7,len(r)))
    X[0]=np.where(first,(1-a)*r,0); X[1]=np.where(first,0,(1-a)*r); X[2]=(a-s1)*r; X[3]=(s2-s3)*r; X[4]=(s3-s4)*r; X[5]=(s4-w)*r; X[6]=(s1-s2)*r; return X
if __name__=="__main__":
    M=real(); p6=M.p6[:-1]; sig=btc_sig(M); sz=np.minimum(.4/(btc_vol(M)*365**.5),1); n=len(p6); ev=np.repeat(M.days>=START,4); O={}; W=[]; B=[]; S=[]; Z_=[]; LW=[]; W2=[]; B2=[]
    for h in range(4):
        q=p6[h::4]; w,b=chain(sig[h::4],sz[h::4],q); m=pd.Series(q).rolling(200).mean().values; low=np.where(np.isnan(m),False,q<m); w2,b2=chain(sig[h::4],sz[h::4],q,low=low); up=lambda x:np.repeat(np.r_[0.,x],4)[4-h:][:n]
        for K,x in((W,w),(B,b),(S,sig[h::4]),(Z_,np.nan_to_num(sz[h::4])),(LW,low.astype(float)),(W2,w2),(B2,b2)): K.append(up(x))
    print('same as bench',float(np.abs(np.mean(W,0)-mint(M)['wb']).max()),'200-day',float(np.abs(np.mean(W2,0)-__import__('sys').modules['__main__'].__dict__.get('zz',np.mean(W2,0))).max()))
    # legs on daily closes (00 UTC marks)
    pd_=p6[::4]; d0=int(np.argmax(M.days>=START)); LB=[(a+d0,b+d0) for a,b in legs(pd_[d0:],.10,.10)]
    gi=np.flatnonzero(M.dec&(M.days>=START)); LG=[(gi[a],gi[b]) for a,b in legs(M.pg[gi],.10,.05)]
    r=M.r6; share=.125; inleg=np.full(n,-1); first=np.zeros((4,n),bool)
    for k,(a,b) in enumerate(LB):
        inleg[4*a:4*b]=k
        for h in range(4): on=np.flatnonzero(W[h][4*a:4*b]>0); first[h,4*a:4*a+(on[0] if len(on) else 4*(b-a))]=True
    # outside the rises "late" cannot be told from "out": signal off is one cause there
    def table(W,B,low,nm):
        X=sum(share*split(W[h],S[h],Z_[h],B[h],r,first[h],LW[h] if low else None) for h in range(4)); costs=account(M,dict(wb=np.mean(W,0),wg=gold_hold(M)),parts=True,start=None); yr=ev.sum()/1460; I=(inleg>=0)&ev; U=ev&~I; o={}
        for i,c in enumerate(CA+['200-day rule']): o[c]=dict(missed_in_rises=100*X[i][I].sum()/yr,saved_outside=-100*X[i][U].sum()/yr,net_lost=100*X[i][ev].sum()/yr)
        off=100*(X[0]+X[1]); o['signal off, all']=dict(missed_in_rises=off[I].sum()/yr,saved_outside=-off[U].sum()/yr,net_lost=off[ev].sum()/yr); hold=.5*r*100; got=.5*np.mean(W,0)*r*100; o['full half held']=dict(in_rises=hold[I].sum()/yr,outside=hold[U].sum()/yr); o['MINT got']=dict(in_rises=got[I].sum()/yr,outside=got[U].sum()/yr); o['trading costs']=float(-100*costs[['btc_cost']][START:].sum().iloc[0]/yr)
        print(nm); [print('  ',k,clean(v)) for k,v in o.items()]; return o,X
    O['Bitcoin, Best MINT'],X=table(W,B,False,'Bitcoin, Best MINT'); O['Bitcoin, with 200-day rule'],X2=table(W2,B2,True,'with 200-day')
    rows=[]
    for k,(a,b) in enumerate(LB):
        z=slice(4*a,4*b); wm=np.mean(W,0)[z]; on=np.flatnonzero(wm>0); full=50*r[z].sum(); got=50*(wm*r[z]).sum(); x=100*X[:,z].sum(1); fo=first.mean(0)[z].sum()/4; rows.append(dict(market='Bitcoin',low=str(M.days[a].date()),high=str(M.days[b].date()),rise_pct=100*(pd_[b]/pd_[a]-1),days=b-a,days_until_first_purchase=round(float(fo),1),average_holding=float(wm.mean()),full_half_points=full,mint_points=got,share_caught=got/full,**{c:x[i] for i,c in enumerate(CA)},**{'200-day rule, if used':100*X2[6][z].sum()},biggest_cause=CA[int(np.argmax(x[:6]))]))
    # gold: decision on session j, filled at the next session's close
    sg=gold_sig(M); gz=np.minimum(.12/(gold_vol(M)*252**.5),1); i_=np.flatnonzero(M.dec); w,b=chain(np.nan_to_num(sg[i_]),gz[i_],M.pg[i_]); f=lambda x:np.r_[0.,0.,x[:-2]]    # in force during the move INTO session j: decided at j-2, filled at j-1
    pr=M.pg[i_]; rg=np.r_[0.,pr[1:]/pr[:-1]-1]; Wg,Bg,Sg,Zg=f(w),f(b),f(np.nan_to_num(sg[i_])),f(np.nan_to_num(gz[i_])); eg=M.days[i_]>=START; print('gold check against bench',float(36500*np.abs((.5*Wg*rg)[eg].sum()-account(M,mint(M),parts=True).gold.sum()))/365)
    pos={d:j for j,d in enumerate(i_)}; LL=[(pos[a],pos[b]) for a,b in LG]; ing=np.full(len(i_),-1); fg=np.zeros(len(i_),bool)
    for k,(a,b) in enumerate(LL): ing[a+1:b+1]=k; on=np.flatnonzero(Wg[a+1:b+1]>0); fg[a+1:a+1+(on[0] if len(on) else b-a)]=True
    Xg=.5*split(Wg,Sg,Zg,Bg,rg,fg); yr=ev.sum()/1460; I=(ing>=0)&eg; U=eg&~I; o={}
    for i,c in enumerate(CA): o[c]=dict(missed_in_rises=100*Xg[i][I].sum()/yr,saved_outside=-100*Xg[i][U].sum()/yr,net_lost=100*Xg[i][eg].sum()/yr)
    o['full half held']=dict(in_rises=50*rg[I].sum()/yr,outside=50*rg[U].sum()/yr); o['MINT got']=dict(in_rises=50*(Wg*rg)[I].sum()/yr,outside=50*(Wg*rg)[U].sum()/yr); O['Gold']=o; print('Gold'); [print('  ',k,clean(v)) for k,v in o.items()]
    for k,(a,b) in enumerate(LL):
        z=slice(a+1,b+1); x=100*Xg[:,z].sum(1); full=50*rg[z].sum(); got=50*(Wg[z]*rg[z]).sum(); rows.append(dict(market='Gold',low=str(M.days[i_[a]].date()),high=str(M.days[i_[b]].date()),rise_pct=100*(pr[b]/pr[a]-1),days=int(i_[b]-i_[a]),days_until_first_purchase=round(float(fg[z].sum()*365/252),1),average_holding=float(Wg[z].mean()),full_half_points=full,mint_points=got,share_caught=got/full,**{c:x[i] for i,c in enumerate(CA)},**{'200-day rule, if used':0.},biggest_cause=CA[int(np.argmax(x[:6]))]))
    T=pd.DataFrame(rows); T.to_csv(OUT+'missed_rises.csv',index=False,float_format='%.2f'); pd.set_option('display.width',260,'display.max_columns',30,'display.max_rows',200); print(T.round(1).to_string())
    for m,g in T.groupby('market'): O[f'{m} rises']=dict(number=len(g),caught_over_half=int((g.share_caught>.5).sum()),caught_nothing=int((g.mint_points<=.05*g.full_half_points).sum()),median_share=float(g.share_caught.median()),median_wait=float(g.days_until_first_purchase.median()),biggest_cause=g.biggest_cause.value_counts().to_dict(),by_size={str(q):dict(n=len(h),caught=float(h.mint_points.sum()/h.full_half_points.sum())) for q,h in g.groupby(pd.cut(g.rise_pct,[0,15,25,50,1000]))}); print(m,clean(O[f'{m} rises']))
    # false starts: purchases outside or ending at a loss
    save('p2a',O)
