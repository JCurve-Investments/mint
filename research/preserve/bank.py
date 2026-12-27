"""python3 -B bank.py <bank> <histories> <part> <parts> [names] -> /tmp/pr/<bank>_<part>.pkl: per history return, worst fall, swing and great winners kept, for versions 2, 3, 4, 6
banks: train (playground's 26 markets, new seeds), calm (reviewer A's market cap_and_gap), exam (the hidden bank, once, after the freeze)"""
from rules2 import *; import pickle,time,os
def get(bank):
    if bank=='train': import pg; return pg.WORLDS,(lambda w,h:pg.make(w,h,15001,1.5)),(lambda w:pg.FAM[w])
    if bank=='calm': sys.path.insert(0,'/home/user/mint/research/playground/review_a'); import attack; return ['cap_and_gap']+['gold_and_bitcoin_tops'],(lambda w,h:attack.make(w,h+5000)),(lambda w:'calm crash' if w=='cap_and_gap' else 'tops')
    sys.path.insert(0,'/home/user/exam2'); import exam2; return list(exam2.WORLDS),exam2.make,(lambda w:exam2.WORLDS[w]['family'])
def tops(w,p):
    r=p[1:]/p[:-1]-1; g=50*w*r; d=np.diff(np.r_[0,(w>0).astype(int),0]); return [(a,b,g[a:b].sum()) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if b>S0]
if __name__=='__main__':
    bank,n,p,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); L,mk,fam=get(bank); N={'base':{}}|CAND|RIV
    if len(sys.argv)>5: N={x:N[x] for x in ['base']+sys.argv[5].split(',')+list(RIV)}
    J=[(w,h) for w in L for h in range(n)][p::k]; out=[]
    for w,h in J:
        M,x=mk(w,h); c={}; P=M.p[::24]
        for v in '2346':
            ep=None
            for q,s in N.items():
                if v=='2' and q in('B3','B4'): continue                       # version 2 has no crash orders
                r,hold=one3(M,x,v,s,c); r=r[S0:]; g=50*hold*(P[1:]/P[:-1]-1)
                if ep is None: ep=tops(hold,P)
                E=[(e[2],g[max(e[0]-2,0):e[1]].sum()) for e in ep if e[2]>8]
                out.append((fam(w),w,h,v,q,float(cagr(r)),float(fall(r)),float((r-M.ir[S0:]).std()),sum(e[0] for e in E),sum(e[1] for e in E),float(M.ir[S0:].mean()*36500)))
    os.makedirs('/tmp/pr',exist_ok=True); pd.DataFrame(out,columns='fam world h ver name ret fall sw topb topo tb'.split()).to_pickle(f'/tmp/pr/{bank}_{p}.pkl')
