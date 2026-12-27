"""The calm-then-crash market taken apart: python3 -B forensic.py <part> ; python3 -B forensic.py read. 200 histories, version 6 (and 2, 3, 4 for the single removals). Five causes removed in every combination, Shapley shares."""
import sys,itertools,pickle; from rules2 import *
sys.path.insert(0,'/home/user/mint/research/playground/review_a'); import attack
CA=('size above its long-run level','gold together with Bitcoin','crash orders','orders late, costs wide','no exit inside the fall')
def run_(M,x,v,S,c,fl):
    s={}
    if 0 in S: s['floor']=fl                                              # size as if the swing were what it was before the calm
    if 1 in S: s['nog']=True
    if 2 in S: s['crash']=0.
    if 3 in S: x=x|dict(bad=None,hurt=None); c=c.setdefault('t',{})
    if 4 in S: s['stop']=.10                                              # forensic: out at the first of four daily orders after a fall of 10%
    return one3(M,x,v,s,c)
if __name__=='__main__':
    if sys.argv[1]!='read':
        p=int(sys.argv[1]); O=[]
        for h in range(5000+p,5200,4):
            M,x=attack.make('cap_and_gap',h); c={}; q=M.p[::24]; fl=float(np.nanmedian(eng.evol(q)[60:200])); P=M.p
            for v in '6234':
                for n in range(6):
                    for S in itertools.combinations(range(5),n):
                        if v!='6' and 1<n<5: continue
                        r,hold=run_(M,x,v,S,c,fl); r=r[S0:]; e=np.r_[1,np.cumprod(1+r)]; f=1-e/np.maximum.accumulate(e); O.append((h,v,S,float(cagr(r)),float(fall(r)),int(np.argmax(f))))
                if v=='6':
                    ra,hold=run_(M,x,v,(),c,fl); L_=[]
                    for d in x['hostile'][::2]:
                        d-=attack.PRE
                        if 0<=d<len(hold)-3: i=24*d; lo=i+int(np.argmin(P[i:i+48])); hi=P[max(i-1,0)]; nx=P[min((i//6+1)*6,len(P)-1)]; L_.append((hold[d],np.log(P[lo]/hi),np.log(min(nx,hi)/hi),lo-i,100*(np.prod(1+ra[d:d+2])-1),M.kd[d:d+2].sum()*10))
                    O.append((h,'ev',L_,0,0,0))
        pickle.dump(O,open(f'/tmp/pr/for_{p}.pkl','wb')); sys.exit()
    O=sum([pickle.load(open(f'/tmp/pr/for_{p}.pkl','rb')) for p in range(4)],[]); D=pd.DataFrame([o for o in O if o[1]!='ev'],columns='h v S ret fall at'.split()); T=D.groupby(['v','S']).agg(ret=('ret','mean'),fall=('fall','median'),f90=('fall',lambda x:x.quantile(.9)),worst=('fall','max'))
    from math import factorial as F_
    for m in('fall','f90','worst','ret'):
        g=T.loc['6'][m]; sh=[]
        for i in range(5):
            z=0.
            for n in range(5):
                for S in itertools.combinations([j for j in range(5) if j!=i],n): z+=F_(n)*F_(4-n)/F_(5)*(g[S]-g[tuple(sorted(S+(i,)))])
            sh.append(z)
        print(m,'all',round(g[()],1),'none',round(g[(0,1,2,3,4)],1),'shares',dict(zip(CA,np.round(sh,1))))
    for v in '2346': print('version',v,'as it is',T.loc[v].loc[[()]].round(1).values.tolist(),'without one:',{CA[i][:22]:T.loc[v].loc[[(i,)]].round(1).values[0].tolist() for i in range(5)})
    E=pd.DataFrame([e for o in O if o[1]=='ev' for e in o[2]],columns='hold fall before_next hours acct crash'.split()); print('events a history',len(E)/200); print(E.describe().round(2).to_string()); print('events at holding over .6:',(E.hold>.6).mean(),'share of the fall that is over before the next order',(E.before_next.sum()/E.fall.sum()).round(2)); T.reset_index().to_csv('out/forensic.csv',index=False,float_format='%.2f')
