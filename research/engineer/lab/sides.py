"""Side questions from the stored runs: python3 -B sides.py ; writes out/sides.csv. `long`: runs Generator 1 with 364-day blocks first; `band`: how often a wish is not traded."""
from lab import *
import gen
def pair(R,F,nm,a,b,eq=True):
    """a less b; eq: b is scaled with T-bills to a's swing"""
    x,y=R[:,nm.index(a)],R[:,nm.index(b)]; s=(x-F).std()/(y-F).std(); y=scaled(y,F,s) if eq else y; d=cagr(x)-cagr(y); f=fall(x)-fall(y); n=len(d)**.5; return d.mean(),d.std()/n,f.mean(),f.std()/n
Q=[('corrected brake, 6 less 5','6','5',0),('corrected brake, equal swing','6','5',1),('corrected brake without crash orders, equal swing','E','L',1),('200-day rule, equal swing','L','2',1),('200-day rule with corrected brake, equal swing','E','2',1),('crash orders, 5 less without','5','L',0),('repair A, 6','6A','6',0),('repair A, 2','2A','2',0),('repair B on A','6B','6A',0),('repair C on B','6C','6B',0),('repair C on B, equal swing','6C','6B',1)]
def run(tag='',ws=WORLDS,gens=(1,2)):
    rows=[]
    for w in ws:
        for g in gens:
            f=f'{TMP}{tag}{w}_{g}.npz'
            if not os.path.exists(f): continue
            Z=np.load(f); nm=list(Z['names']); R,F=Z['R'].astype('f8'),Z['F'].astype('f8')
            for q,a,b,eq in Q:
                if a in nm and b in nm: d,e,k,l=pair(R,F,nm,a,b,eq); rows.append(dict(question=tag+q,world=w,generator=g,gain=d,err=e,fall=k,fall_err=l))
    return rows
def longblocks(n=300):
    gen.LONG[0]=52
    for w in('neutral','sober','bear','noedge'): simulate(w,1,n,names=['2','5','6','L','E'],tag='long_')
    gen.LONG[0]=13
@njit
def missed(p,s,v,lo,ma,ev):
    n=len(p); e=k=1.; h=0.; pl=pb=False; c=t=0
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
        b=e<.85*k; l=ma and lo[i]; w=0. if not(s[i]>0 and v[i]==v[i]) else min(min(.4/(v[i]*365**.5),1.)*(.5 if b else 1.)*(.5 if l else 1.),.85); go=abs(w-h)>.2 or (w==0 and h>0) or (ma and l!=pl and w!=h) or (ev and w>0 and (h==0 or b!=pb))
        if go: h=w
        pl=l; pb=b
        if i>=n-N3: t+=w>0; c+=w>0 and h==0
    return c,t
def band(n=100):
    rows=[]
    for w in('neutral','sideways','false','reversal','whipsaw'):
        for g in(1,2):
            C=np.zeros((2,2))
            for h in range(n):
                M=finish(*make(w,g,h))
                for a in range(4): 
                    q=M.p[6*a::24]; v=eng.evol(q); s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; m=pd.Series(q).rolling(200).mean().values; lo=np.where(m==m,q<m,False)
                    for k,ma in enumerate((False,True)): C[k]+=missed(q,s,v,lo,ma,False)
            rows.append(dict(world=w,generator=g,wish_not_opened_plain=100*C[0,0]/C[0,1],wish_not_opened_with_rule=100*C[1,0]/C[1,1]))
    D=pd.DataFrame(rows); D.to_csv(HERE+'/out/band.csv',index=False,float_format='%.3g'); print(D.round(1).to_string())
if __name__=='__main__':
    a=sys.argv[1:]
    if 'long' in a: longblocks()
    if 'band' in a: band()
    D=pd.DataFrame(run()+run('long_')); D.to_csv(HERE+'/out/sides.csv',index=False,float_format='%.3g'); pd.set_option('display.width',250,'display.max_rows',500); D['t']=[f'{x:+.1f} ({e:.1f}) / {f:+.1f}' for x,e,f in zip(D.gain,D.err,D.fall)]; D['world']=pd.Categorical(D.world,WORLDS)
    for q,z in D.groupby('question',sort=False): print('\n',q,'  gain (error) / fall'); print(z.pivot(index='world',columns='generator',values='t').T.T.to_string())
