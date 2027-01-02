from score import *
@njit(cache=True)
def capped(HT,HL,ex,c):
    """holding = twin + d, |d| <= .85 x cushion, cushion = 1 - .9 x twin wealth / learner wealth; known before each day. Returns holding and lowest wealth ratio"""
    n=len(HT); q=1.; lo=1.; O=np.zeros(n); a=b=0.
    for i in range(n):
        cu=max(1-.9/q,0.)*.85; h=min(max(HL[i],HT[i]-cu),HT[i]+cu); h=max(h,0.); rl=h*ex[i]-c*abs(h-a); rt=HT[i]*ex[i]-c*abs(HT[i]-b); a=h; b=HT[i]
        q*=max(1+rl,1e-6)/max(1+rt,1e-6); lo=min(lo,q); O[i]=h
    return O,lo
