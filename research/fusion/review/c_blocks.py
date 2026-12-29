import numpy as np
def blocks(n,B,L,seed):
    g=np.random.default_rng(seed); k=int(np.ceil(n/L)); s=g.integers(0,n,(B,k)); return ((s[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n])%n
