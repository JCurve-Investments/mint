from d3a import *
def rep(B,U=None,lab=''):
    R={}
    for b in B:
        st=(LV[b].sum(0)>=3); i0=int(np.argmax(st))+522; base=book(b,freeze=0)
        for k,a in dict(kelly=dict(freeze=-1,norm=0),kelly_shrunk=dict(freeze=-1,norm=0,sh=.9),shares=dict(freeze=-1,norm=1),shares_wide=dict(freeze=-1,norm=1,line=.3),linked=dict(freeze=-1,norm=-1),bookswing=dict(freeze=-1,norm=3)).items():
            o=book(b,250,**a); R.setdefault(k+' gross',[]).append(gain(o[0],base[0],i0)); R.setdefault(k+' net',[]).append(gain(o[0]-o[1],base[0]-base[1],i0))
            R.setdefault(k+' swing ratio',[]).append((np.array([o[0][i0:].std()/base[0][i0:].std()]),np.array([1.])))
    print(lab); [print(f'   {k:26s} %+.3f'%est(v)[0] if 'ratio' in k else f'   {k:26s} %+.3f (%.3f)'%est(v)) for k,v in R.items() if 'ratio' not in k]
if __name__=='__main__':
    BK={}
    for k in ('share','futfx','coin'): I=[i for i in range(len(nm)) if kd[i]==k]; BK[k]=[np.array(I)[b] for b in draw([k]*len(I),I,LV,30,12,2)]
    BK['mixed']=draw(kd,nm,LV,40,12,1)
    for k,B in BK.items(): rep(B,lab='real '+k)
    # planted: real moves with their sign shuffled by day (all markets together: links kept, pay gone), then a pay of .7 a year per unit of own swing added whenever held
    S0=A[:,2].copy(); g=np.random.default_rng(5); sg=g.choice([-1.,1.],A.shape[2]); tgv=np.where(A[:,1]>0,A[:,1],1)
    A[:,2]=(S0*sg+np.where(A[:,0]>0,1/tgv,0)/261**.5*.7/261**.5*1.)*LV     # u in target units; own daily swing in target units = 1/(g root 261)
    for k,B in BK.items(): rep(B,lab='planted equal pay '+k)
