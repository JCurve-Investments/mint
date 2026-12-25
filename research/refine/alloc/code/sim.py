"""Growth and worst fall of many histories, 5.5 and N/365 years."""
import numpy as np
from numba import njit
@njit(cache=True)
def paths(ix,z,add):
    """z: daily returns of one mix, add: extra per history; returns growth a year and worst fall at closes for two horizons"""
    B,N=ix.shape; o=np.empty((B,4))
    for b in range(B):
        e=0.; pk=0.; f=0.
        for i in range(N):
            e+=np.log1p(z[ix[b,i]]+add[b]); pk=max(pk,e); f=max(f,pk-e)
            if i==2007: o[b,0]=100*(np.exp(e*365/2008)-1); o[b,1]=100*(1-np.exp(-f))
        o[b,2]=100*(np.exp(e*365/N)-1); o[b,3]=100*(1-np.exp(-f))
    return o
