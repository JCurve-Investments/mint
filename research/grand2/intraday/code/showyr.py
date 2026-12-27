import sys,numpy as np
from showmap import load,ms
n,E,G,ym=load(sys.argv[1],sys.argv[2],sys.argv[4] if len(sys.argv)>4 else '')
for k in sys.argv[3].split(','):
    i=n.index(k);print(k)
    for y in sorted({m[:4] for m in ym}):
        q=np.array([m[:4]==y for m in ym])
        for b in(0,1):
            mu,t=ms(E[i,b,1][:,q]);print('  ',y,['rank ','top10'][b],' '.join(f'{a:6.1f}({c:5.1f})' for a,c in zip(mu,t)))
        mu,t=ms(G[i][:,:,q]);print('     by size, H=6,24,96:',' | '.join(' '.join(f'{mu[j,g]:5.1f}({t[j,g]:4.1f})' for g in range(4)) for j in(2,4,6)))
