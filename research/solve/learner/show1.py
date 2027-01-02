from score import *; import sys
S,Q,WW=pickle.load(open(W+sys.argv[1],'rb'))
def line(r,kinds=FAM,wt=None):
    o=''
    for key in 'gnd': g=pool(r,key,kinds,wt); o+=f"{key} {g[0]:+.3f} ({g[1]:.3f}) "; 
    g=pool(r,'n',kinds,wt); iv=pool(r,'n',kinds,'iv'); return o+f"| inv.var. net {iv[0]:+.3f} ({iv[1]:.3f}) | "+' '.join(f"{k} {v[0]:+.3f}({v[1]:.3f})" for k,v in g[2].items())+' | fall '+' '.join(f"{np.mean([x[2]['fall'][0]/x[2]['fall'][1] for x in r if x[0]==k and x[2] and x[2]['fall'][1]>0]):.3f}" for k in kinds)
if __name__=='__main__':
    for nm in S:
        for f,r in S[nm].items(): print(f'{nm:12s}{f:7s}',line(r))
