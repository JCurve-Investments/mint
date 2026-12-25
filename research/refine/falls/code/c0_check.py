from base import *
M=real(); m=mint(M); a=account(M,m); l,W,B,L=long200(M); b=account(M,l); c=rf(M); W0,_,_=books(M.p6,ma=False); print('book engine equals bench',np.abs(W0.mean(0)-m['wb']).max())
for x in(a,b,a[A20:],b[A20:]): k=metrics(x,c[x.index[0]:]); print({q:round(float(k[q]),2) for q in('cagr','maxdd','sharpe','vol')})
G,C,H,d=mixes(); print('GROWTH gap',(G.sum(1)-d.GROWTH).abs().max(),'CORE gap',(C.sum(1)-d.CORE).abs().max()); print((G.mean()*36500).round(2).to_dict()); print((C.mean()*36500).round(2).to_dict())
for k in('CORE','GROWTH','MINT + 200-day'): x=d[k]; z=metrics(x,d['T-bills']); print(k,round(z['cagr'],2),round(z['maxdd'],2))
print('reserve open share',H.res_open.mean(), H.res_open.groupby(H.res_open.index.year).mean().round(2).to_dict())
# planted check: later prices changed must not move earlier holdings
M2=real(); M2.p6=M2.p6.copy(); M2.p6[9000:]*=1.7; W2,_,_=books(M2.p6); print('future blind',np.abs(W2[:,:9000]-W[:,:9000]).max())
