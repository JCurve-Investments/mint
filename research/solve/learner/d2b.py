from d2a import *
R=pickle.load(open(W+'d2a.pkl','rb')); cv=[]
def table(f,kd,hs=slice(None)):
    """per clone: money (net, points at 10% swing) less E1, and grades, averaged over markets weighted by years"""
    G=[];wt=[]
    for m,k,ppy,A in R:
        if k!=kd: continue
        a=A[f].astype(float)[:,:,hs]; y=a[0,5].sum()/ppy
        if y<1 or a[I0,1].sum()<=0: continue
        s=a.sum(2); n=s[:,5]; sd=np.sqrt(np.maximum(s[:,1]/n-(s[:,0]/n)**2,1e-12)); q=10*ppy**.5
        c=s[:,2]/n/sd*q; mon=(s[:,0]/n)/sd*q; on=s[I0,4]/n[I0]
        pay0=s[:,4]/n/sd*ppy**.5*np.sqrt(0+1); pay1=s[:,3]/n/sd*1.25; G.append(np.array([mon-c,c,pay1*10,pay0/pay0[I0]])); wt.append(y)
    G=np.average(np.array(G),0,weights=wt); return G
if __name__=='__main__':
    X=pd.DataFrame(index=pd.MultiIndex.from_tuples(C,names=['speed','shape','band']))
    for f in 'BG':
        for kd in FAM:
            k_=204 if kd=="coin" else 186; G=table(f,kd); n=G[0]-G[0][I0]; c=G[1]; g1=G[2]/G[2][I0]-1; g0=G[3]-1; X[f,kd]=n
            h1=table(f,kd,slice(0,k_));h2=table(f,kd,slice(k_,212)); z=lambda a,b:np.corrcoef(a,b)[0,1]; a_,b_=h1[0]-h1[0][I0],h2[0]-h2[0][I0]
            print(f,kd,'level E1',G[0][I0].round(2),'| link money with grade a=1 %.2f, a=0 %.2f, cost %.2f | money to 2012 with money after %.2f; grade a=1 to 2012 with itself after %.2f'%(z(n,g1),z(n,g0),z(n,-c),z(a_,b_),z(h1[2]/h1[2][I0],h2[2]/h2[2][I0])),'| best',C[int(n.argmax())],n.max().round(2),'best by a=1',C[int(g1.argmax())],n[g1.argmax()].round(2),'by a=0',C[int(g0.argmax())],n[g0.argmax()].round(2))
    M=X.groupby(level=['shape']).mean(); print(M.round(3)); print(X.groupby(level=['speed']).mean().round(3)); print(X.groupby(level=['band']).mean().round(3)); print(X.xs(1.,level='shape').xs(20,level='speed').round(3)); print(X.mean(axis=1).unstack('speed').round(3))
