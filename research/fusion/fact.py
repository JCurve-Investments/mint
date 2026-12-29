"""Full factorial of seven switches of X1 (PREREG 1). python3 -B fact.py run <part> <parts> <histories> ; python3 -B fact.py read. Shapley shares of return, typical fall, and return at the full version's swing"""
from rules4 import *; import itertools,pickle,glob,math
KEY=['T trend signal','V size by swing','G gentler entry','B brake','L 200-day rule','K crash orders','O gold half']
def form(b): T_,V,G,B,L,K,O=b; return dict(sig=float(T_),vol=float(V),G=.5*G,brake=.15 if B else 9.,ma=float(L),crash=.10 if K else 0.,nog=not O)
ALL=list(itertools.product((0,1),repeat=7))
def shap(v):
    n=7; o=np.zeros(n)
    for i in range(n):
        for b in ALL:
            if b[i]: continue
            s=sum(b); a=list(b); a[i]=1; o[i]+=math.factorial(s)*math.factorial(n-s-1)/math.factorial(n)*(v[tuple(a)]-v[b])
    return o
def pair(v):
    """average extra effect of two switches together, over the settings of the others"""
    P_=np.zeros((7,7))
    for i in range(7):
        for j in range(i+1,7): P_[i,j]=np.mean([(lambda f:f(1,1)-f(1,0)-f(0,1)+f(0,0))(lambda x,y:v[tuple(x if k==i else y if k==j else b[k] for k in range(7))]) for b in ALL if not b[i] and not b[j]])
    return P_
def meas(R,ir,full):
    s=(full-ir).std(); q=[]
    for r in R: u=(r-ir).std(); q.append((cagr(r),fall(r),cagr(scaled(r,ir,s/u)) if u>1e-9 else cagr(ir)))
    return np.array(q)
if __name__=='__main__':
    if sys.argv[1]=='run':
        import scen; p,k,n=map(int,sys.argv[2:5]); O=[]
        for w,h in [(w,h) for w in scen.WORLDS for h in range(n)][p::k]:
            M,x=scen.make(w,h); c={}; R=[account(M,x,form(b),c)[0][S0:] for b in ALL]; O.append((w,h,meas(R,M.ir[S0:],R[-1])))
        pickle.dump(O,open(f'/tmp/fu/fact_{p}.pkl','wb'))
    else:
        import past4; from past4 import world,win; pd.set_option('display.width',220,'display.max_columns',30); T_=[]
        for a in('2015-10-01','2020-01-01'):
            z=[]
            for s in range(6):
                M=world(s); c={}; on=win(a); X=dict(mult=1.,late=0,bad=None,ev={},hurt=None); R=[account(M,X,form(b),c)[0][on] for b in ALL]; z.append(meas(R,M.ir[on],R[-1]))
            z=np.mean(z,0); T_.append((f'past {a[:4]}',z))
        O=[o for f in glob.glob('/tmp/fu/fact_*.pkl') for o in pickle.load(open(f,'rb'))]
        W={}
        for w,h,q in O: W.setdefault(w,[]).append(q)
        fam=lambda q:np.c_[np.mean(q,0)[:,0],np.median(q,0)[:,1],np.mean(q,0)[:,2]]
        Z={w:fam(q) for w,q in W.items()}; T_+=[('26 stress',np.mean([Z[w] for w in Z if w[0]!='o'],0)),('ordinary',np.mean([Z[w] for w in Z if w[0]=='o'],0))]; rows=[]
        for t,z in T_:
            for j,m in enumerate(('return','worst fall','return at equal swing')):
                v={b:z[i,j] for i,b in enumerate(ALL)}; rows.append([t,m]+list(shap(v).round(2))+[round(v[ALL[0]],1),round(v[ALL[-1]],1)])
                if j!=1 or t=='26 stress':
                    P_=pair(v); q=sorted([(P_[i,k],KEY[i][0]+KEY[k][0]) for i in range(7) for k in range(i+1,7)],key=lambda e:-abs(e[0]))[:5]; print(t,m,'strongest pairs',[(b,round(float(a),2)) for a,b in q])
            v=z; i=len(ALL)-1; print(t,'take one out of the full version (return, fall, return at equal swing):',{KEY[k][0]:[round(float(v[ALL.index(tuple(0 if g==k else 1 for g in range(7)))][j]-v[i][j]),2) for j in range(3)] for k in range(7)})
        T=pd.DataFrame(rows,columns=['where','measure']+KEY+['none','all']); T.to_csv('out/shapley.csv',index=False); print(T.to_string(index=False))
        one=[]
        for w in Z: one.append([w]+[round(Z[w][-1][j]-Z[w][ALL.index(tuple(0 if g==k else 1 for g in range(7)))][j],2) for k in range(7) for j in(1,2)])
        F_=pd.DataFrame(one,columns=['world']+[f'{k[0]} {m}' for k in KEY for m in('fall','eq')]); F_.to_csv('out/parts_by_family.csv',index=False); print(F_.to_string(index=False))
