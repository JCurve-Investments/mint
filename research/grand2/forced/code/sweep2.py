"""Round 1 remedy: orders only while the whole market falls (cause found in cause.py). Design + choice months."""
import sys;from port import *
from sweep import *
os.makedirs(RUN+'g',exist_ok=True)
GATES={'none':[],'br25':[('br',.25)],'br50':[('br',.5)],'br25live':[('br',.25),('dead',-.4)],'br50live':[('br',.5),('dead',-.4)],'c60':[('c60',-.03)],'br25down':[('br',.25),('down',0),('dead',-.4)],'lone':None}
EX.update({'h2':(120,0),'h12':(720,0)})
def main(a,b):
    for m in sorted(U):
        if not(a<=m<=b) or os.path.exists(RUN+f'g/{m}.parquet') or not os.path.exists(D+m+'.npy'): continue
        d=load(m);B=ctx(d);M=market(d);R=[]
        for i in range(d['n']):
            p=prep(d,i);F=cache(d,i,p,B,M);J=[]
            for kind,k in(('A',.03),('A',.05),('A',.08),('B',.03)):
                for s in(1,-1):
                    lv=level(p,kind,k,s)
                    for g,q in GATES.items():
                        if q is None: G=~gate(d,i,p,F,M,[('br',.1)],s)
                        else: G=gate(d,i,p,F,M,q,s)
                        L=gated(lv,G);J+=[(f'{kind}{k}|{g}',s,ex,L) for ex in('m15','h1','h4','h12','h24','half4h')]
            r=fills(d,i,p,B,J)
            if r is not None: R.append(feats(F,M,p,r))
        if R:
            r=pd.concat(R)
            for q in r.columns:
                if r[q].dtype=='f8': r[q]=r[q].astype('f4')
            r.to_parquet(RUN+f'g/{m}.parquet');print(m,len(r),flush=True)
if __name__=='__main__': main(*sys.argv[1:3])
