"""Floor under the high (partials' best 'shape', closed on MINT v1) on the two fused halves at the planned ratio .85: arithmetic only. Days drawn in 60-day blocks."""
import numpy as np,pandas as pd
P='/home/user/mint/research/bottle2/'; B=pd.read_csv(P+'base_btc.csv',index_col=0,parse_dates=True); G=pd.read_csv(P+'base_gold.csv',index_col=0,parse_dates=True)
x=.5*B.e1+.5*G.e1.reindex(B.index).fillna(0); e=(x-B.tb)[:'2025-06-26'].values; sd=e.std(); n=len(e); g=np.random.default_rng(5); T=int(365*5.5); N=6000; tb=.03/365
def draw(ratio): return ((g.integers(0,n,(N,T//60+1))[:,:,None]+np.arange(60))%n).reshape(N,-1)[:,:T]
for nm,jump in(('as drawn',0),('with a -22% day at 1% a year (Bitcoin halves at full size)',.01)):
    r=e[draw(0)]-e.mean()+.85*sd/365**.5
    if jump: r=np.where(g.random(r.shape)<jump/365,-.22,r)
    def run(size):
        E=np.ones(N); H=np.ones(N); f=np.zeros(N)
        for t in range(T): s=size(E,H); E=E*(1+tb+s*r[:,t]); H=np.maximum(H,E); f=np.maximum(f,1-E/H)
        return 100*(np.median(E)**(1/5.5)-1),100*np.median(f),100*np.quantile(f,.95)
    K=[.1,.2,.3,.4,.5,.6,.7,.8,.9,1.]; Z=np.array([run(lambda E,H,k=k:k) for k in K]); print(nm); print('constant sizes: size, return, typical fall, 1 in 20'); [print(k,z.round(1)) for k,z in zip(K,Z)]
    for fl,m in((.10,5.5),(.15,4),(.20,4),(.25,3)):
        z=run(lambda E,H:np.clip(m*(E/H-(1-fl))/(E/H),0,1)); print(f'floor {fl:.2f} x{m}: return {z[0]:.1f}, typical {z[1]:.1f}, 1 in 20 {z[2]:.1f} | against constant: same typical {z[0]-np.interp(z[1],Z[:,1],Z[:,0]):+.1f}, same 1 in 20 {z[0]-np.interp(z[2],Z[:,2],Z[:,0]):+.1f}')
