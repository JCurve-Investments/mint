"""All variants, one month at a time -> run/fills/<month>.parquet"""
import sys;from eng import *
os.makedirs(RUN+'fills',exist_ok=True)
VAR=[('A',.03),('A',.05),('A',.08),('A',.12),('V',10),('V',20),('B',.01),('B',.02),('B',.03),('B',.05),('C',(.05,.02))]
def main(a,b):
    for m in sorted(U):
        if not(a<=m<=b) or os.path.exists(RUN+f'fills/{m}.parquet') or not os.path.exists(D+m+'.npy'): continue
        d=load(m);B=ctx(d);M=market(d);R=[]
        for i in range(d['n']):
            p=prep(d,i);F=cache(d,i,p,B,M)
            J=[]
            for kind,k in VAR:
                for s in(1,-1): lv=level(p,kind,k,s);J+=[(kind+str(k if kind!='C' else '52'),s,ex,lv) for ex in EX]
            r=fills(d,i,p,B,J)
            if r is not None: R.append(feats(F,M,p,r))
        if not R: continue
        r=pd.concat(R)
        for q in r.columns:
            if r[q].dtype=='f8': r[q]=r[q].astype('f4')
        r.to_parquet(RUN+f'fills/{m}.parquet');print(m,len(r),flush=True)
if __name__=='__main__': main(*sys.argv[1:3])
